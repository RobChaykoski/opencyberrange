"""A fair, bounded queue for standalone RangeBox launches.

The bounded hold in the launch route absorbs a burst, but it is first-come-wins:
everyone retrying at once races for the freed slot. This queue makes the order
explicit — one ticket per learner, the head may spawn, everyone else is told
their place and an estimate.

Design notes:

* **Admission, not a race.** Only the head of the queue (or a learner holding a
  reservation) may launch. The reservation exists so a learner who is told "it's
  your turn" cannot lose the slot to someone arriving later.
* **Bounded.** Past ``QUEUE_MAX`` the service refuses instead of promising a
  wait it cannot keep. A learner 20th in line is better served by "try later".
* **Shared across workers.** The default store is Valkey/Redis (the same URI the
  login throttle uses); an in-process store keeps development and tests working
  when no cache is configured.
"""

from __future__ import annotations

import os
import threading
import time
import uuid

try:  # present in production; the fallback keeps local runs safe
    import redis
except ImportError:  # pragma: no cover - packaging error
    redis = None  # type: ignore[assignment]

QUEUE_MAX = 10
RESERVATION_SECONDS = 60
TICKET_TTL_SECONDS = 15 * 60
AVERAGE_HOLD_SECONDS = 240

_QUEUE_KEY = "rangebox:queue"
_RESERVATION_PREFIX = "rangebox:reservation:"


class QueueFull(Exception):
    """The queue is at its bound; the caller should be told to come back."""


def _redis_uri() -> str:
    uri = (os.environ.get("RATELIMIT_STORAGE_URI") or "").strip()
    return uri if uri.startswith(("redis://", "rediss://")) else ""


class MemoryStore:
    """In-process store: development, tests, and cache-outage fallback."""

    def __init__(self):
        self._entries: list[tuple[float, str]] = []  # (joined_at, user_id)
        self._reservations: dict[str, float] = {}  # user_id -> expires_at
        self._lock = threading.Lock()

    def entries(self):
        now = time.time()
        with self._lock:
            self._entries = [
                (joined, uid)
                for joined, uid in self._entries
                if now - joined < TICKET_TTL_SECONDS
            ]
            for uid, expires in list(self._reservations.items()):
                if expires <= now:
                    del self._reservations[uid]
            return list(self._entries)

    def add(self, user_id: str) -> None:
        with self._lock:
            if not any(uid == user_id for _, uid in self._entries):
                self._entries.append((time.time(), user_id))

    def remove(self, user_id: str) -> None:
        with self._lock:
            self._entries = [(j, uid) for j, uid in self._entries if uid != user_id]
            self._reservations.pop(user_id, None)

    def reserve(self, user_id: str) -> None:
        with self._lock:
            self._reservations[user_id] = time.time() + RESERVATION_SECONDS

    def reservation(self, user_id: str) -> bool:
        with self._lock:
            expires = self._reservations.get(user_id)
            if expires is None:
                return False
            if expires <= time.time():
                del self._reservations[user_id]
                return False
            return True


class RedisStore:
    """Valkey/Redis store so every worker sees the same queue."""

    def __init__(self, client):
        self._client = client

    def entries(self):
        rows = self._client.zrange(_QUEUE_KEY, 0, -1, withscores=True)
        now = time.time()
        out = []
        for member, score in rows:
            user_id = member.decode() if isinstance(member, bytes) else member
            if now - score >= TICKET_TTL_SECONDS:
                self._client.zrem(_QUEUE_KEY, member)
                continue
            out.append((score, user_id))
        return out

    def add(self, user_id: str) -> None:
        # NX keeps one ticket per learner even if two requests race.
        self._client.zadd(_QUEUE_KEY, {user_id: time.time()}, nx=True)

    def remove(self, user_id: str) -> None:
        self._client.zrem(_QUEUE_KEY, user_id)
        self._client.delete(f"{_RESERVATION_PREFIX}{user_id}")

    def reserve(self, user_id: str) -> None:
        self._client.set(f"{_RESERVATION_PREFIX}{user_id}", "1", ex=RESERVATION_SECONDS)

    def reservation(self, user_id: str) -> bool:
        return bool(self._client.exists(f"{_RESERVATION_PREFIX}{user_id}"))


_memory_store = MemoryStore()
_redis_client = None
_redis_lock = threading.Lock()


def _store():
    """Return the shared store. Falls back to memory when no cache is configured."""
    global _redis_client
    uri = _redis_uri()
    if not uri or redis is None:
        return _memory_store
    with _redis_lock:
        if _redis_client is None:
            try:
                _redis_client = redis.Redis.from_url(uri, decode_responses=False)
                _redis_client.ping()
            except Exception:  # pragma: no cover - cache outage
                _redis_client = None
                return _memory_store
        return RedisStore(_redis_client)


def set_store(store) -> None:
    """Replace the store (tests inject MemoryStore here)."""
    global _memory_store
    _memory_store = store


def status(user_id: str) -> dict:
    """This learner's place in line, or a not-queued state."""
    store = _store()
    entries = store.entries()
    for index, (_, uid) in enumerate(entries):
        if uid == user_id:
            position = index + 1
            return {
                "queued": True,
                "position": position,
                "size": len(entries),
                "admitted": store.reservation(user_id) or position == 1,
                "eta_seconds": (position - 1) * AVERAGE_HOLD_SECONDS,
            }
    return {"queued": False, "position": 0, "size": len(entries), "admitted": False, "eta_seconds": 0}


def join(user_id: str) -> dict:
    """Join the line, or return the place the learner already holds."""
    store = _store()
    current = status(user_id)
    if current["queued"]:
        return current
    if current["size"] >= QUEUE_MAX:
        raise QueueFull(
            f"The queue is full ({QUEUE_MAX} waiting). Try again in a few minutes."
        )
    store.add(user_id)
    # The head is admitted immediately once a slot exists; the launch route
    # decides that, so the reservation is taken here only for the head.
    result = status(user_id)
    if result["position"] == 1:
        store.reserve(user_id)
        result["admitted"] = True
    return result


def leave(user_id: str) -> dict:
    _store().remove(user_id)
    return status(user_id)


def claim(user_id: str) -> bool:
    """May this learner launch now?

    True when nobody is waiting, when they are the head, or when they hold a
    reservation. Successful launches call ``leave`` to hand the slot on.
    """
    store = _store()
    entries = store.entries()
    if not entries:
        return True
    if entries[0][1] == user_id:
        store.reserve(user_id)
        return True
    return store.reservation(user_id)


def ticket_id() -> str:
    """Kept for callers that want to key a client-side ticket."""
    return uuid.uuid4().hex
