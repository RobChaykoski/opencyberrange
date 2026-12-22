"""Generated route-protection gate.

Every `/api` operation in the OpenAPI schema must either declare a recognized
auth/permission dependency or appear in the reviewed public-route allowlist.
This catches a new unprotected route before it reaches production.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.main import app
from app.security.route_audit import (
    _HTTP_METHODS,
    _normalize_path,
    audit_public_routes,
    load_public_routes,
)

ROOT = Path(__file__).resolve().parents[3]
EXPORTED_OPENAPI = ROOT / "docs" / "_project_overview" / "openapi.json"


def test_openapi_operations_match_runtime_routes():
    report = audit_public_routes(app)
    assert report["runtime_only"] == []
    assert report["openapi_only"] == []


def test_checked_in_openapi_matches_live_operations():
    assert EXPORTED_OPENAPI.is_file(), "run scripts/export-openapi.py"
    exported = json.loads(EXPORTED_OPENAPI.read_text(encoding="utf-8"))
    exported_ops = {
        (method.upper(), _normalize_path(path))
        for path, methods in (exported.get("paths") or {}).items()
        if path.startswith("/api/")
        for method in methods
        if method.lower() in _HTTP_METHODS
    }
    live_ops = {
        (method.upper(), _normalize_path(path))
        for path, methods in (app.openapi().get("paths") or {}).items()
        if path.startswith("/api/")
        for method in methods
        if method.lower() in _HTTP_METHODS
    }
    assert exported_ops == live_ops, "re-run scripts/export-openapi.py"


def test_every_api_route_is_protected_or_allowlisted():
    report = audit_public_routes(app)
    assert report["total"] > 500
    assert report["public"] > 0
    assert report["missing"] == [], (
        "API routes without an auth dependency or reviewed public allowlist entry: "
        f"{report['missing'][:20]}"
    )


def test_public_route_allowlist_has_no_stale_or_unreviewed_entries():
    entries = load_public_routes()
    assert entries
    seen = set()
    for entry in entries:
        method = str(entry.get("method", "")).upper()
        path = str(entry.get("path", ""))
        assert method in {m.upper() for m in _HTTP_METHODS}, entry
        assert path.startswith("/api/"), entry
        assert str(entry.get("reason", "")).strip(), entry
        key = (method, path)
        assert key not in seen, f"duplicate allowlist entry {key}"
        seen.add(key)

    report = audit_public_routes(app)
    assert report["stale"] == [], (
        "public-route allowlist entries that are no longer public or do not exist: "
        f"{report['stale']}"
    )
