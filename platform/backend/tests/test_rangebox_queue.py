"""The standalone RangeBox queue: order, admission, bounds, and hand-off."""
from __future__ import annotations

import pytest

from app.services import rangebox_queue as q


@pytest.fixture(autouse=True)
def memory_store(monkeypatch):
    store = q.MemoryStore()
    q.set_store(store)
    monkeypatch.setattr(q, "QUEUE_MAX", 3)
    yield store
    q.set_store(q.MemoryStore())


def test_first_learner_is_admitted_and_holds_a_reservation(memory_store):
    state = q.join("alice")

    assert state == {
        "queued": True,
        "position": 1,
        "size": 1,
        "admitted": True,
        "eta_seconds": 0,
    }
    assert memory_store.reservation("alice") is True


def test_second_learner_waits_behind_the_first():
    q.join("alice")
    bob = q.join("bob")

    assert bob["position"] == 2
    assert bob["admitted"] is False
    assert bob["eta_seconds"] == q.AVERAGE_HOLD_SECONDS


def test_joining_twice_does_not_jump_the_line():
    q.join("alice")
    q.join("bob")

    again = q.join("bob")

    assert again["position"] == 2
    assert again["size"] == 2


def test_only_the_head_may_launch(monkeypatch):
    q.join("alice")
    q.join("bob")

    assert q.claim("alice") is True
    assert q.claim("bob") is False
    assert q.claim("stranger") is False


def test_a_successful_launch_hands_the_slot_on():
    q.join("alice")
    q.join("bob")

    q.leave("alice")

    assert q.status("bob")["position"] == 1
    assert q.claim("bob") is True
    assert q.status("alice")["queued"] is False


def test_leaving_clears_the_reservation(memory_store):
    q.join("alice")
    q.leave("alice")

    assert memory_store.reservation("alice") is False
    assert q.claim("anyone") is True


def test_the_queue_is_bounded():
    q.join("a")
    q.join("b")
    q.join("c")

    with pytest.raises(q.QueueFull) as caught:
        q.join("d")

    assert "full" in str(caught.value).lower()


def test_a_stale_ticket_ages_out(monkeypatch):
    q.join("alice")
    q.join("bob")

    # Pretend the first ticket is older than its TTL.
    monkeypatch.setattr(q, "TICKET_TTL_SECONDS", 0)

    assert q.status("bob")["position"] == 0
    assert q.status("bob")["queued"] is False
