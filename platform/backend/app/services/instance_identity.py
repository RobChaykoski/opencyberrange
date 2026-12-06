"""Local deployment identity for this running instance.

HA is optional, and the host witness/collector may not be installed. The admin
UI still needs a local, always-available answer to "which instance is this, and
is it serving as a failover?" that never probes a peer, never promotes a
database, and never writes host state.

Identity sources, highest priority first:

1. ``/etc/ocr-ha/identity.json`` -- written by
   ``scripts/record-instance-identity.sh`` when an operator promotes or records
   an instance.
2. ``OCR_INSTANCE_*`` environment variables -- useful for Compose deployments
   that generate their environment from a deployment profile.
3. ``ENVIRONMENT`` / ``OCR_DEPLOYMENT_MODE`` -- the environment name only.

A missing identity is reported as ``unknown`` rather than guessed. The module
never returns a host address, credential, or peer probe result.
"""

from __future__ import annotations

import json
import os
import re
import socket
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.config import settings
from app.version import APP_VERSION

DEFAULT_IDENTITY_PATH = Path("/etc/ocr-ha/identity.json")
IDENTITY_PATH_ENV = "OCR_INSTANCE_FILE"
CACHE_TTL_SECONDS = 15.0

VALID_ROLES = {"primary", "standby"}
VALID_MODES = {"primary", "standby", "failover"}

_CACHE_LOCK = threading.Lock()
_CACHE: dict[str, Any] = {"key": None, "expires": 0.0, "value": None}


def _identity_path() -> Path:
    return Path(os.environ.get(IDENTITY_PATH_ENV) or DEFAULT_IDENTITY_PATH)


def _clean(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def _document(path: Path) -> dict[str, Any]:
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _environment() -> str:
    value = _clean(os.environ.get("ENVIRONMENT")) or settings.ENVIRONMENT
    value = (value or "development").strip().lower()
    return "production" if value in {"production", "prod"} else value


CONTAINER_ID = re.compile(r"^[0-9a-f]{12}$")


def _hostname() -> str | None:
    """Best-effort short host name; never raises.

    A container without an explicit hostname reports its container ID, which is
    noise rather than an identity. The production Compose file mounts the host
    name at /host/hostname so the card can still name the instance.
    """

    for path in (
        os.environ.get("OCR_HOSTNAME_FILE"),
        "/host/hostname",
        "/etc/hostname",
    ):
        if not path:
            continue
        try:
            value = Path(path).read_text(encoding="utf-8").strip().split(".")[0]
        except OSError:
            continue
        if value and not CONTAINER_ID.match(value):
            return value
    try:
        value = socket.gethostname().split(".")[0]
    except OSError:
        return None
    if not value or CONTAINER_ID.match(value):
        return None
    return value


def _from_sources(document: dict[str, Any]) -> dict[str, Any]:
    """Merge the identity file, environment variables, and the hostname.

    A running app is serving by definition, so an unrecorded host is reported
    as the serving instance. A failover is never inferred: it must be recorded
    explicitly, because guessing it from hostnames would be worse than saying
    nothing.
    """

    def pick(key: str, env: str) -> str | None:
        return _clean(document.get(key)) or _clean(os.environ.get(env))

    environment_source = any(
        os.environ.get(name) for name in (
            "OCR_INSTANCE_NODE",
            "OCR_INSTANCE_ROLE",
            "OCR_INSTANCE_MODE",
            "OCR_INSTANCE_EXPECTED_PRIMARY",
            "OCR_INSTANCE_PROMOTED_AT",
            "OCR_INSTANCE_PROMOTED_FROM",
        )
    )
    node = pick("node", "OCR_INSTANCE_NODE") or _hostname()
    if document:
        source = "file"
    elif environment_source:
        source = "environment"
    elif node:
        source = "hostname"
    else:
        source = "default"

    role = (pick("role", "OCR_INSTANCE_ROLE") or "").lower() or None
    if role not in VALID_ROLES:
        role = "primary" if node else None

    mode = (pick("mode", "OCR_INSTANCE_MODE") or "").lower() or None
    if mode not in VALID_MODES:
        mode = None

    return {
        "node": node,
        "role": role,
        "mode": mode,
        "expected_primary": pick("expected_primary", "OCR_INSTANCE_EXPECTED_PRIMARY"),
        "promoted_at": pick("promoted_at", "OCR_INSTANCE_PROMOTED_AT"),
        "promoted_from": pick("promoted_from", "OCR_INSTANCE_PROMOTED_FROM"),
        "note": pick("note", "OCR_INSTANCE_NOTE"),
        "source": source,
    }


def _derive_mode(identity: dict[str, Any]) -> str:
    mode = identity.get("mode")
    if mode in VALID_MODES:
        return mode

    role = identity.get("role")
    expected = identity.get("expected_primary")
    node = identity.get("node")
    if role == "standby":
        return "standby"
    if role == "primary":
        if expected and node and expected.lower() != node.lower():
            return "failover"
        return "primary"
    return "unknown"


def _detail(mode: str, identity: dict[str, Any]) -> str:
    node = identity.get("node") or "this instance"
    other = identity.get("expected_primary") or identity.get("promoted_from")
    if mode == "failover":
        target = f" in place of {other}" if other else ""
        return f"{node} is serving as the failover instance{target}."
    if mode == "standby":
        return f"{node} is a standby; it is not serving learner traffic."
    if mode == "primary":
        detail = f"{node} is the serving instance for {identity['environment']}."
        if identity.get("source") in {"hostname", "default"}:
            detail += (
                " The identity is inferred; record it with "
                "scripts/record-instance-identity.sh so a failover is explicit."
            )
        return detail
    return (
        "No deployment identity is recorded on this host. Set "
        "OCR_INSTANCE_NODE/ROLE or write /etc/ocr-ha/identity.json."
    )


def snapshot() -> dict[str, Any]:
    """Return the local identity snapshot, cached for 15 seconds."""

    path = _identity_path()
    try:
        stat = path.stat()
        key = (str(path), stat.st_mtime_ns, stat.st_size)
    except OSError:
        key = (str(path), "missing")

    now = time.monotonic()
    with _CACHE_LOCK:
        if _CACHE["key"] == key and _CACHE["expires"] > now:
            return _CACHE["value"]

    document = _document(path) if key[1] != "missing" else {}
    identity = _from_sources(document)
    identity["environment"] = _environment()
    mode = _derive_mode(identity)
    identity["mode"] = mode
    identity["failover"] = mode == "failover"
    identity["recorded"] = identity["source"] in {"file", "environment"}
    identity["available"] = True
    identity["release"] = APP_VERSION
    identity["checked_at"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    identity["detail"] = _detail(mode, identity)

    with _CACHE_LOCK:
        _CACHE.update(
            {
                "key": key,
                "expires": now + CACHE_TTL_SECONDS,
                "value": identity,
            }
        )
    return identity


def reset_cache() -> None:
    """Clear the module cache (tests and the identity recording script)."""

    with _CACHE_LOCK:
        _CACHE.update({"key": None, "expires": 0.0, "value": None})
