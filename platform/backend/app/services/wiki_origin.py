"""Browser-facing origins for the platform and its workbook.

The workbook is same-origin by default: it is served under ``/wiki/`` on the
same host and certificate as the SPA, which works on any deployment — an IP, a
LAN name, a proxied domain, or a self-signed host. A split origin is opt-in and
comes only from the administrator setting; HSTS makes a certificate mistake on a
split origin impossible for a learner to bypass, so the platform never invents
one on the operator's behalf.
"""

from __future__ import annotations

from urllib.parse import urlsplit


def _first_header(request, name: str) -> str:
    value = request.headers.get(name) or ""
    return value.split(",")[0].strip()


def _request_host(request) -> str:
    return _first_header(request, "x-forwarded-host") or _first_header(request, "host")


def _request_scheme(request) -> str:
    forwarded = _first_header(request, "x-forwarded-proto")
    return forwarded or (request.url.scheme or "").lower()


def normalize_origin(value: str) -> str:
    """Return a canonical https origin, or '' when the value is not one."""
    raw = (value or "").strip()
    if not raw:
        return ""
    try:
        parsed = urlsplit(raw)
        port = parsed.port
    except ValueError:
        return ""
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
    ):
        return ""
    host = parsed.hostname
    if ":" in host:  # IPv6 literal
        host = f"[{host}]"
    netloc = host if port in (None, 443) else f"{host}:{port}"
    return f"https://{netloc}"


def app_origin(request) -> str:
    """The browser-facing SPA origin for this request, when it is HTTPS."""
    if _request_scheme(request) != "https":
        return ""
    host = _request_host(request)
    if not host:
        return ""
    return normalize_origin(f"https://{host}")
