"""The capacity hold: wait, then succeed or refuse truthfully.

Driving the real pool to full on a shared host means spawning containers until
the memory-derived ceiling is reached, which is not a test. These exercise the
route's hold directly with a fake manager and a patched sleep, so the timing
logic is proved without touching a host.
"""
from __future__ import annotations

import contextlib
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.routers import rangebox as router
from app.services.docker_manager import RangeBoxCapacityError


class FakeManager:
    """Fails the first N spawns, then succeeds."""

    def __init__(self, failures: int, in_use: int = 8, maximum: int = 8):
        self.failures = failures
        self.in_use = in_use
        self.MAX_CONCURRENT_RANGEBOXES = maximum
        self.attempts = 0

    def spawn_standalone_rangebox(self, user_id, image=None, username=None):
        self.attempts += 1
        if self.attempts <= self.failures:
            raise RangeBoxCapacityError(f"Server at capacity ({self.in_use}/{self.MAX_CONCURRENT_RANGEBOXES} RangeBoxes running)")
        return "container-abc"

    def _count_running_rangeboxes(self):
        return self.in_use

    def get_standalone_rangebox_ip(self, user_id):
        return "10.0.0.9"


# The route carries slowapi's rate-limit decorator, which insists on a real
# Request object; these tests exercise the handler body, not the limiter.
launch = getattr(router.standalone_rangebox_launch, "__wrapped__", router.standalone_rangebox_launch)


def user():
    return SimpleNamespace(id=7, username="learner", role="student")


@pytest.fixture
def no_sleep(monkeypatch):
    slept: list[float] = []

    async def fake_sleep(seconds):
        slept.append(seconds)

    monkeypatch.setattr(router.asyncio, "sleep", fake_sleep)
    return slept


@pytest.fixture
def no_lock(monkeypatch):
    monkeypatch.setattr(router, "rangebox_spawn_lock", contextlib.nullcontext)


@pytest.mark.asyncio
async def test_launch_waits_for_a_slot_and_then_succeeds(monkeypatch, no_sleep, no_lock):
    manager = FakeManager(failures=2)
    monkeypatch.setattr(router, "docker_manager", manager)
    monkeypatch.setattr(router, "CAPACITY_WAIT_SECONDS", 30)

    result = await launch(
        request=None, current_user=user(), image=None
    )

    assert result["container_id"] == "container-abc"
    assert manager.attempts == 3, "it retried after the capacity errors"
    assert no_sleep == [1.0, 1.0], "it waited a second between attempts"


@pytest.mark.asyncio
async def test_launch_refuses_truthfully_when_the_wait_expires(monkeypatch, no_lock):
    manager = FakeManager(failures=99, in_use=8, maximum=8)
    monkeypatch.setattr(router, "docker_manager", manager)
    monkeypatch.setattr(router, "CAPACITY_WAIT_SECONDS", 3)
    # A fake clock: the hold is bounded by wall time, so the sleep must advance it.
    clock = [0.0]
    monkeypatch.setattr(router.time, "monotonic", lambda: clock[0])

    async def advance(seconds):
        clock[0] += seconds

    monkeypatch.setattr(router.asyncio, "sleep", advance)

    with pytest.raises(HTTPException) as caught:
        await launch(
            request=None, current_user=user(), image=None
        )

    error = caught.value
    assert error.status_code == 503
    assert error.headers["Retry-After"] == "5"
    assert error.detail["in_use"] == 8
    assert error.detail["max"] == 8
    assert error.detail["retry_after"] == 5
    assert "capacity" in error.detail["message"].lower()
    assert manager.attempts > 1, "it re-checked rather than refusing at once"


@pytest.mark.asyncio
async def test_a_queued_learner_is_told_their_place(monkeypatch, no_lock):
    from app.services import rangebox_queue as queue

    queue.set_store(queue.MemoryStore())
    queue.join("someone-else")
    queue.join("7")  # the test user is second in line

    manager = FakeManager(failures=0)
    monkeypatch.setattr(router, "docker_manager", manager)

    with pytest.raises(HTTPException) as caught:
        await launch(request=None, current_user=user(), image=None)

    assert caught.value.status_code == 409
    assert caught.value.detail["queued"] is True
    assert caught.value.detail["position"] == 2
    assert manager.attempts == 0, "a queued learner must not race for a spawn"


@pytest.mark.asyncio
async def test_a_missing_image_still_fails_immediately(monkeypatch, no_sleep, no_lock):
    from app.services.docker_manager import RangeBoxImageUnavailableError

    class MissingImage(FakeManager):
        def spawn_standalone_rangebox(self, user_id, image=None, username=None):
            raise RangeBoxImageUnavailableError("image kali is not built")

    manager = MissingImage(failures=0)
    monkeypatch.setattr(router, "docker_manager", manager)

    with pytest.raises(HTTPException) as caught:
        await launch(
            request=None, current_user=user(), image="kali"
        )

    assert caught.value.status_code == 409
    assert no_sleep == [], "a missing image is not a capacity wait"
