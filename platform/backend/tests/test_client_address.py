"""Client address resolution behind the deployment proxy."""

from __future__ import annotations

from starlette.requests import Request

from app import ratelimit


def _request(client: str, headers: dict[str, str] | None = None) -> Request:
    raw = [
        (name.lower().encode("latin-1"), value.encode("latin-1"))
        for name, value in (headers or {}).items()
    ]
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "https",
            "path": "/",
            "raw_path": b"/",
            "query_string": b"",
            "headers": raw,
            "server": ("testserver", 443),
            "client": (client, 12345),
        }
    )


def test_trusted_proxy_uses_the_forwarded_client(monkeypatch):
    monkeypatch.setenv("OCR_TRUSTED_PROXIES", "172.16.16.11")
    request = _request("172.16.16.11", {"x-forwarded-for": "203.0.113.9, 172.16.16.11"})
    assert ratelimit.client_address(request) == "203.0.113.9"


def test_untrusted_peer_ignores_the_header(monkeypatch):
    monkeypatch.setenv("OCR_TRUSTED_PROXIES", "172.16.16.11")
    request = _request("198.51.100.7", {"x-forwarded-for": "203.0.113.9"})
    assert ratelimit.client_address(request) == "198.51.100.7"


def test_no_header_returns_the_peer(monkeypatch):
    monkeypatch.setenv("OCR_TRUSTED_PROXIES", "172.16.16.11")
    assert ratelimit.client_address(_request("172.16.16.11")) == "172.16.16.11"


def test_no_trusted_proxies_configured_uses_the_peer(monkeypatch):
    monkeypatch.delenv("OCR_TRUSTED_PROXIES", raising=False)
    request = _request("172.16.16.11", {"x-forwarded-for": "203.0.113.9"})
    assert ratelimit.client_address(request) == "172.16.16.11"
