"""Guest access policy.

Guest access is fail-closed: it is off unless ``guest_access_enabled`` is true,
and a lab is eligible only when its slug is in ``guest_lab_allowlist``. The
helpers clamp numeric caps so a bad setting cannot disable the control or
exhaust the lab pool.
"""

from __future__ import annotations

from app.services import settings_service

_TRUE = {"1", "true", "yes", "on"}

DEFAULT_SESSION_MINUTES = 45
DEFAULT_MAX_CONCURRENT = 5


def _value(db, key: str, default: str = "") -> str:
    value = settings_service.get_setting(db, key)
    return str(value if value is not None else default)


def is_enabled(db) -> bool:
    return _value(db, "guest_access_enabled", "false").strip().lower() in _TRUE


def allowed_lab_slugs(db) -> list[str]:
    raw = _value(db, "guest_lab_allowlist", "")
    seen: set[str] = set()
    slugs: list[str] = []
    for part in raw.replace("\r", "\n").replace(",", "\n").split("\n"):
        slug = part.strip().lower()
        if slug and slug not in seen:
            seen.add(slug)
            slugs.append(slug)
    return slugs


def is_lab_allowed(db, slug: str) -> bool:
    if not is_enabled(db) or not slug:
        return False
    return slug.strip().lower() in set(allowed_lab_slugs(db))


def _clamped_int(db, key: str, default: int, low: int, high: int) -> int:
    try:
        value = int(_value(db, key, str(default)))
    except (TypeError, ValueError):
        return default
    return max(low, min(high, value))


def session_minutes(db) -> int:
    return _clamped_int(
        db, "guest_session_minutes", DEFAULT_SESSION_MINUTES, 5, 120
    )


def max_concurrent(db) -> int:
    return _clamped_int(
        db, "guest_max_concurrent", DEFAULT_MAX_CONCURRENT, 1, 100
    )


def public_policy(db) -> dict:
    """The non-secret policy a future guest surface may expose."""
    return {
        "enabled": is_enabled(db),
        "labs": allowed_lab_slugs(db) if is_enabled(db) else [],
        "session_minutes": session_minutes(db),
        "max_concurrent": max_concurrent(db),
    }
