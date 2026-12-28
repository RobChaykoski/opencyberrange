"""Route authorization audit.

A developer can add a router and forget the authorization dependency. This
audit enumerates the compiled FastAPI routes and reports protected prefixes
that have no recognized authentication or permission dependency.

The default is a startup warning because a public route added by an older
release must not take a running platform down during an upgrade. Set
``OCR_AUTHZ_STRICT=1`` or ``authorization_strict_startup=true`` in an enterprise
deployment to refuse startup instead.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

_PUBLIC_ALLOWLIST = Path(__file__).with_name("public_routes.json")
_PATH_PARAM_RE = re.compile(r"\{([^}:]+):[^}]+\}")
_HTTP_METHODS = ("get", "post", "put", "patch", "delete")


def _normalize_path(path: str) -> str:
    """Match OpenAPI templates while keeping FastAPI path converters intact."""
    return _PATH_PARAM_RE.sub(r"{\1}", path)


def load_public_routes(path: Path | None = None) -> list[dict]:
    """Load the reviewed public-route allowlist."""
    target = path or _PUBLIC_ALLOWLIST
    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("routes"), list):
        raise ValueError(f"invalid public route allowlist: {target}")
    return data["routes"]


def _runtime_operations(app) -> dict[tuple[str, str], object]:
    operations: dict[tuple[str, str], object] = {}
    for route in _iter_routes(getattr(app, "routes", [])):
        path = getattr(route, "path", "")
        if not path.startswith("/api/"):
            continue
        for method in route.methods or set():
            if method.lower() in _HTTP_METHODS:
                operations[(method.upper(), _normalize_path(path))] = route
    return operations


def _openapi_operations(app) -> set[tuple[str, str]]:
    operations: set[tuple[str, str]] = set()
    for path, methods in (app.openapi().get("paths") or {}).items():
        if not path.startswith("/api/"):
            continue
        for method in methods:
            if method.lower() in _HTTP_METHODS:
                operations.add((method.upper(), _normalize_path(path)))
    return operations


def audit_public_routes(app, allowlist: list[dict] | None = None) -> dict:
    """Audit every OpenAPI operation against auth dependencies and the allowlist.

    The operation list is generated from the live OpenAPI schema. Runtime route
    objects supply the dependency tree. Any route without a recognized auth or
    permission dependency must be in the reviewed allowlist; stale allowlist
    entries and OpenAPI/runtime route drift are reported too.
    """
    entries = load_public_routes() if allowlist is None else allowlist
    allowed = {(str(item["method"]).upper(), _normalize_path(str(item["path"]))) for item in entries}
    runtime = _runtime_operations(app)
    openapi_ops = _openapi_operations(app)
    missing_dependencies: list[dict] = []
    public_seen: set[tuple[str, str]] = set()

    for method, path in sorted(openapi_ops):
        route = runtime.get((method, path))
        if route is None:
            missing_dependencies.append(
                {"method": method, "path": path, "name": "", "reason": "openapi route missing from runtime"}
            )
            continue
        names = _dependency_calls(route.dependant)
        if names & _AUTH_CALLS:
            continue
        key = (method, path)
        if key in allowed:
            public_seen.add(key)
        else:
            missing_dependencies.append(
                {
                    "method": method,
                    "path": path,
                    "name": getattr(route, "name", ""),
                    "dependencies": sorted(name for name in names if name),
                }
            )

    stale = sorted(allowed - public_seen)
    return {
        "total": len(openapi_ops),
        "public": len(public_seen),
        "missing": missing_dependencies,
        "stale": stale,
        "runtime_only": sorted(set(runtime) - openapi_ops),
        "openapi_only": sorted(openapi_ops - set(runtime)),
    }


def _iter_routes(routes):
    """Yield effective routes across FastAPI's lazy included-router wrappers."""
    for route in routes or []:
        # FastAPI 0.170+ exposes resolved routes as effective_route_contexts();
        # older lazy-router builds used effective_candidates().
        contexts = getattr(route, "effective_route_contexts", None)
        if callable(contexts) and hasattr(route, "original_router"):
            yield from contexts()
            continue
        candidates = getattr(route, "effective_candidates", None)
        if callable(candidates) and hasattr(route, "original_router"):
            yield from _iter_routes(candidates())
            continue
        if hasattr(route, "path") and hasattr(route, "dependant"):
            yield route

_AUTH_CALLS = {
    "get_current_user",
    "get_current_active_user",
    "get_current_admin_user",
    "get_current_institution_admin_user",
    "get_current_instructor_user",
    "get_current_reporting_user",
    "require_permission",
    "require_allowed",
}

# Routes under these prefixes must have an authorization dependency.
_PROTECTED_PREFIXES = (
    "/api/admin",
    "/api/consent/admin",
    "/api/instructor",
    "/api/reports",
    "/api/audit",
    "/api/profile",
    "/api/dna",
    "/api/cyber-dna",
    "/api/evidence",
    "/api/competencies",
    "/api/workbook-answers",
    "/api/journeys",
    "/api/impact",
    "/api/recognition",
    "/api/archive",
    "/api/practice",
    "/api/capstones",
    "/api/competency-reviews",
    "/api/identity",
    "/api/lti",
    "/api/setup",
    "/api/security",
    "/api/nice",
    "/api/governance",
)

# Authentication routes that are intentionally public. Sensitive auth routes
# (sessions, export, delete-account, change-password, MFA, impersonation) are
# deliberately absent and must keep an auth dependency.
_PUBLIC_PREFIXES = (
    "/api/auth/login",
    "/api/auth/register",
    "/api/auth/forgot",
    "/api/auth/reset",
    "/api/auth/sso",
    "/api/auth/verify",
    "/api/reports/verify",
    "/api/exercises/verify",
    "/api/badges/public",
    "/api/public",
    "/api/about",
    "/api/version",
    "/api/setup",
    "/api/lti/jwks",
    "/api/lti/login",
    "/api/lti/launch",
)


def _is_public(path: str) -> bool:
    return any(path == prefix or path.startswith(prefix + "/") for prefix in _PUBLIC_PREFIXES)


def _is_protected_scope(path: str) -> bool:
    if _is_public(path):
        return False
    if path.startswith("/api/auth"):
        if _is_public(path):
            return False
        return any(
            token in path
            for token in (
                "/me",
                "/sessions",
                "/export",
                "/delete-account",
                "/change-password",
                "/mfa",
                "/impersonate",
                "/settings",
                "/profile",
            )
        )
    return any(
        path == prefix or path.startswith(prefix + "/")
        for prefix in _PROTECTED_PREFIXES
    )


def _dependency_calls(dependant, seen: set[int] | None = None) -> set[str]:
    seen = seen or set()
    if id(dependant) in seen:
        return set()
    seen.add(id(dependant))
    names: set[str] = set()
    for dependency in getattr(dependant, "dependencies", []) or []:
        call = getattr(dependency, "call", None)
        if call is not None:
            names.add(getattr(call, "__name__", ""))
            if getattr(call, "__permission__", None):
                names.add("require_permission")
        names.update(_dependency_calls(dependency, seen))
    return names


def audit_routes(app) -> dict:
    protected = 0
    missing: list[dict] = []
    for route in _iter_routes(getattr(app, "routes", [])):
        path = route.path
        if not path.startswith("/api/"):
            continue
        if not _is_protected_scope(path):
            continue
        protected += 1
        names = _dependency_calls(route.dependant)
        if names & _AUTH_CALLS:
            continue
        methods = sorted(
            method for method in (route.methods or set()) if method not in {"HEAD", "OPTIONS"}
        )
        missing.append(
            {
                "path": path,
                "methods": methods,
                "name": route.name,
                "dependencies": sorted(name for name in names if name),
            }
        )
    return {"protected": protected, "missing": missing}


def strict_startup_enabled() -> bool:
    if os.environ.get("OCR_AUTHZ_STRICT", "").lower() in {"1", "true", "yes"}:
        return True
    try:
        from app.database import SessionLocal
        from app.services import settings_service

        db = SessionLocal()
        try:
            value = settings_service.get_setting_fresh(
                db, "authorization_strict_startup", "false"
            )
        finally:
            db.close()
        return (value or "").strip().lower() in {"true", "1", "yes", "on"}
    except Exception:
        return False


def raise_for_missing(report: dict) -> None:
    missing = report.get("missing") or []
    if not missing:
        return
    detail = ", ".join(
        f"{'/'.join(item['methods']) or 'GET'} {item['path']}" for item in missing[:20]
    )
    raise RuntimeError(
        "Authorization startup audit failed: "
        f"{len(missing)} protected route(s) have no auth/permission dependency: {detail}"
    )
