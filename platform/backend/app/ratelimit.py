"""Shared rate-limiter construction.

Each router keeps its own ``Limiter`` so its decorators are self-contained, but
they must all point at the same counter store. With the default ``memory://``
store every uvicorn worker keeps a private counter and the effective limit is
multiplied by the worker count. Setting ``RATELIMIT_STORAGE_URI`` (for example
``redis://redis:6379/0``) makes the limits global.
"""
import os

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


def rate_limit_storage_uri() -> str:
    """Return the configured counter backend, defaulting to per-process memory."""
    return os.environ.get("RATELIMIT_STORAGE_URI", "memory://") or "memory://"


def _trusted_proxies() -> set[str]:
    raw = os.environ.get("OCR_TRUSTED_PROXIES", "")
    return {item.strip() for item in raw.split(",") if item.strip()}


def client_address(request: Request) -> str:
    """The client address, honouring X-Forwarded-For only from a trusted proxy.

    Behind the deployment proxy every request arrives from the proxy's address;
    without this the login and spawn limits would apply one shared bucket to
    every learner. Only a peer named in ``OCR_TRUSTED_PROXIES`` may supply the
    header, and the rightmost untrusted hop wins.
    """
    peer = get_remote_address(request)
    trusted = _trusted_proxies()
    if trusted and peer in trusted:
        forwarded = request.headers.get("x-forwarded-for") or ""
        for candidate in reversed(
            [part.strip() for part in forwarded.split(",") if part.strip()]
        ):
            if candidate not in trusted:
                return candidate
    return peer


def user_or_ip_key(request: Request) -> str:
    """Key authenticated limits by user, falling back to the client address.

    get_current_user stores the user on ``request.state`` before the endpoint
    is called, so spawn limits follow the account rather than a shared NAT
    address. Anonymous callers still get the per-IP behaviour.
    """
    user = getattr(request.state, "user", None)
    if user is not None:
        return f"user:{getattr(user, 'id', 'unknown')}"
    return client_address(request)


def create_limiter(**kwargs) -> Limiter:
    """Build a Limiter that honours RATELIMIT_STORAGE_URI."""
    kwargs.setdefault("key_func", client_address)
    kwargs.setdefault("storage_uri", rate_limit_storage_uri())
    # A Redis outage must degrade rate limiting, not take authentication down.
    # Slowapi logs the storage error and falls back to in-process limits.
    kwargs.setdefault("swallow_errors", True)
    kwargs.setdefault("in_memory_fallback_enabled", True)
    return Limiter(**kwargs)
