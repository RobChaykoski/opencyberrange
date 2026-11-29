"""Workbook origin: same-origin by default, split only when configured."""

from __future__ import annotations

import json

from starlette.requests import Request

from app.routers import public_config as public_config_router
from app.services import wiki_origin


def _request(headers=None, scheme="http", path="/api/config/public"):
    raw_headers = [
        (name.lower().encode("latin-1"), value.encode("latin-1"))
        for name, value in (headers or {}).items()
    ]
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": scheme,
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": raw_headers,
            "server": ("testserver", 80),
            "client": ("127.0.0.1", 12345),
        }
    )


def _request_with_split_header(host="ctfd.example.edu"):
    return _request(
        {
            "host": host,
            "x-forwarded-proto": "https",
            "x-forwarded-host": host,
            "x-ocr-wiki-split-origin": f"https://{host}:8443",
        },
        scheme="https",
    )


def _patch_settings(monkeypatch, wiki_origin_value=""):
    def fake_setting(db, key, default=""):
        if key == "wiki_origin":
            return wiki_origin_value
        if key == "require_approval":
            return "true"
        return default

    monkeypatch.setattr(public_config_router, "get_setting_fresh", fake_setting)


def test_public_config_keeps_the_wiki_same_origin_by_default(monkeypatch):
    """No deployment is pushed onto a split origin it never asked for."""
    _patch_settings(monkeypatch)

    response = public_config_router.public_config(_request_with_split_header(), db=object())

    assert json.loads(response.body)["wiki_origin"] == ""


def test_public_config_ignores_an_advertised_split_origin(monkeypatch):
    """A proxy header cannot move the workbook onto an uncertified port."""
    _patch_settings(monkeypatch)

    response = public_config_router.public_config(_request_with_split_header(), db=object())

    assert ":8443" not in json.loads(response.body)["wiki_origin"]


def test_public_config_uses_a_configured_origin(monkeypatch):
    _patch_settings(monkeypatch, wiki_origin_value="https://wiki.example.edu")

    response = public_config_router.public_config(
        _request({"host": "ctfd.example.edu"}), db=object()
    )

    assert json.loads(response.body)["wiki_origin"] == "https://wiki.example.edu"


def test_app_origin_is_the_https_request_origin():
    assert wiki_origin.app_origin(_request_with_split_header()) == "https://ctfd.example.edu"
    assert wiki_origin.app_origin(_request({"host": "ctfd.example.edu"})) == ""
    assert (
        wiki_origin.app_origin(
            _request(
                {"host": "ctfd.example.edu:8443", "x-forwarded-proto": "https"},
                scheme="https",
            )
        )
        == "https://ctfd.example.edu:8443"
    )


def test_normalize_origin_rejects_paths_and_plain_http():
    assert wiki_origin.normalize_origin("https://wiki.example.edu/") == "https://wiki.example.edu"
    assert wiki_origin.normalize_origin("https://wiki.example.edu/wiki/") == ""
    assert wiki_origin.normalize_origin("http://wiki.example.edu") == ""
