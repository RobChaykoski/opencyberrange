"""In-process counters for the security signals shown to administrators.

These are deliberately cheap: the hot paths (token validation, the wiki auth
subrequest) only append a number or bump an integer, and the endpoint that reads
them aggregates on demand. Counters are per worker process, which matches the
supported single-worker deployment; a scale-out deployment reads one worker per
request and should aggregate these from its metrics stack instead.
"""
from __future__ import annotations

import statistics
import threading
import time
from collections import deque

# Bounded windows: a long-running process must not grow without limit.
_LATENCY_SAMPLES = 2000
_WIKI_WINDOW_SECONDS = 15 * 60

_lock = threading.Lock()
_revocation_latencies: deque[float] = deque(maxlen=_LATENCY_SAMPLES)
_revocation_unavailable = 0
_wiki_subrequests: deque[float] = deque()
_pool_saturated = 0


def record_revocation_check(duration_ms: float) -> None:
    with _lock:
        _revocation_latencies.append(float(duration_ms))


def record_revocation_unavailable() -> None:
    global _revocation_unavailable, _pool_saturated
    with _lock:
        _revocation_unavailable += 1
        _pool_saturated += 1


def record_pool_saturation() -> None:
    global _pool_saturated
    with _lock:
        _pool_saturated += 1


def record_wiki_auth_subrequest() -> None:
    now = time.monotonic()
    with _lock:
        _wiki_subrequests.append(now)
        cutoff = now - _WIKI_WINDOW_SECONDS
        while _wiki_subrequests and _wiki_subrequests[0] < cutoff:
            _wiki_subrequests.popleft()


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round((pct / 100) * (len(ordered) - 1))))
    return round(ordered[index], 2)


def snapshot() -> dict:
    """A consistent read of every counter, for one response."""
    with _lock:
        latencies = list(_revocation_latencies)
        now = time.monotonic()
        cutoff = now - _WIKI_WINDOW_SECONDS
        while _wiki_subrequests and _wiki_subrequests[0] < cutoff:
            _wiki_subrequests.popleft()
        wiki_count = len(_wiki_subrequests)
        unavailable = _revocation_unavailable
        saturated = _pool_saturated

    return {
        "revocation": {
            "samples": len(latencies),
            "p50_ms": _percentile(latencies, 50),
            "p95_ms": _percentile(latencies, 95),
            "max_ms": round(max(latencies), 2) if latencies else 0.0,
            "unavailable": unavailable,
        },
        "wiki_auth": {
            "window_minutes": _WIKI_WINDOW_SECONDS // 60,
            "subrequests": wiki_count,
            "per_minute": round(wiki_count / (_WIKI_WINDOW_SECONDS / 60), 2),
        },
        "pool": {"saturated_since_start": saturated},
        "measured": {"revocation_latency": "since process start", "pool": "since process start"},
    }


def reset() -> None:
    """Test hook: clear every counter."""
    global _revocation_unavailable, _pool_saturated
    with _lock:
        _revocation_latencies.clear()
        _wiki_subrequests.clear()
        _revocation_unavailable = 0
        _pool_saturated = 0


def mean_latency() -> float:
    with _lock:
        return round(statistics.fmean(_revocation_latencies), 2) if _revocation_latencies else 0.0
