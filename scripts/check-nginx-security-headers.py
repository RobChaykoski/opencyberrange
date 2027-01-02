"""Static regression check for the SPA security headers.

nginx drops inherited add_header directives when a location declares its own.
This check ensures the shared snippet is included in the SPA entry point and
the deep-link fallback, that the LTI embed locations use their relaxed policy,
and that both snippets still carry the expected controls.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "platform" / "frontend"

SNIPPET = FRONTEND / "security-headers.conf"
NGINX_FILES = [FRONTEND / "nginx.conf", FRONTEND / "nginx-ssl.conf"]

REQUIRED_SNIPPET_MARKERS = [
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
    "Permissions-Policy",
    "Strict-Transport-Security",
]
INCLUDE = "include /etc/nginx/snippets/security-headers.conf;"
EMBED_SNIPPET = FRONTEND / "lti-embed-headers.conf"
EMBED_INCLUDE = "include /etc/nginx/snippets/lti-embed-headers.conf;"
EMBED_MARKERS = [
    "Content-Security-Policy",
    "X-Content-Type-Options",
    "Strict-Transport-Security",
]
EMBED_LOCATIONS = ("location = /lti/deep-link", "location = /lti/callback")


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    failures.append(message)


failures: list[str] = []

if not SNIPPET.exists():
    fail("platform/frontend/security-headers.conf is missing")
else:
    snippet = SNIPPET.read_text(encoding="utf-8")
    for marker in REQUIRED_SNIPPET_MARKERS:
        if marker not in snippet:
            fail(f"security-headers.conf is missing {marker}")
    if "frame-src 'self'" not in snippet:
        fail("security-headers.conf must frame the same-origin workbook")
    if "https://*:8443" in snippet:
        fail(
            "security-headers.conf must not allow a wildcard :8443 frame origin; "
            "a split origin is configured per deployment and must be certified"
        )

for path in NGINX_FILES:
    if not path.exists():
        fail(f"{path.name} is missing")
        continue
    text = path.read_text(encoding="utf-8")
    count = text.count(INCLUDE)
    if count < 2:
        fail(f"{path.name} includes the security snippet {count} time(s), expected at least 2")
    for location in ("location = /index.html", "location / {"):
        if location not in text:
            fail(f"{path.name} is missing {location}")
    if EMBED_INCLUDE not in text:
        fail(f"{path.name} does not include the LTI embed snippet")
    for location in EMBED_LOCATIONS:
        if location not in text:
            fail(f"{path.name} is missing {location}")

if not EMBED_SNIPPET.exists():
    fail("platform/frontend/lti-embed-headers.conf is missing")
else:
    embed = EMBED_SNIPPET.read_text(encoding="utf-8")
    for marker in EMBED_MARKERS:
        if marker not in embed:
            fail(f"lti-embed-headers.conf is missing {marker}")
    if "frame-ancestors https:" not in embed:
        fail("lti-embed-headers.conf must allow an HTTPS LMS frame")
    if "form-action 'self' https:" not in embed:
        fail("lti-embed-headers.conf must allow the HTTPS LMS return POST")
    if "http://localhost:*" not in embed:
        fail("lti-embed-headers.conf must allow a local HTTP LMS for development")
    if "add_header X-Frame-Options" in embed:
        fail("lti-embed-headers.conf must not send X-Frame-Options")


def block_after(text: str, header: str) -> str:
    """Return the body of the first location/server block starting at header."""
    start = text.find(header)
    if start == -1:
        return ""
    end = text.find("\n    }", start)
    return text[start:end] if end != -1 else text[start:]


# Load and abuse controls. Every workbook asset runs an auth subrequest, so the
# answer for a cookie is cached briefly; sign-in is rate-limited at the edge.
# Both are silent if removed, so assert them.
for path in NGINX_FILES:
    if not path.exists():
        continue
    text = path.read_text(encoding="utf-8")
    if "keys_zone=wiki_auth:10m" not in text:
        fail(f"{path.name} has no wiki_auth proxy cache zone")
    wiki_auth = block_after(text, "location = /_wiki_auth {")
    if "proxy_cache wiki_auth;" not in wiki_auth:
        fail(f"{path.name} does not cache the /_wiki_auth subrequest")
    if 'proxy_cache_key "wiki:$cookie_wiki_session";' not in wiki_auth:
        fail(f"{path.name} does not key the wiki auth cache by session cookie")
    if "zone=auth_login:10m" not in text:
        fail(f"{path.name} has no auth_login rate limit zone")
    login = block_after(text, "location = /api/auth/login {")
    if "limit_req zone=auth_login" not in login:
        fail(f"{path.name} does not rate-limit /api/auth/login")

    # /login is an SPA route, but public/login/ holds login imagery. The
    # directory collision must not shadow the Vue route or the workbook
    # redirect target.
    for header in ("location = /login {", "location = /login/ {"):
        login_route = block_after(text, header)
        if not login_route:
            fail(f"{path.name} is missing {header[:-2]}")
        elif "try_files /index.html =404;" not in login_route:
            fail(f"{path.name} {header[:-2]} does not serve the SPA entry point")
        elif INCLUDE not in login_route:
            fail(f"{path.name} {header[:-2]} is missing the security headers include")
    wiki_index = block_after(text, "location = /wiki/ {")
    if "error_page 401 = @wiki_login;" not in wiki_index:
        fail(f"{path.name} /wiki/ must redirect 401 with the named wiki login location")
    if "error_page 403 = @wiki_denied;" not in wiki_index:
        fail(f"{path.name} /wiki/ must redirect 403 with the named wiki denied location")

    # Source maps are not shipped; DevTools probes should be a quiet 404.
    map_probe = block_after(text, "location ~* \\.map$ {")
    if not map_probe or "return 404;" not in map_probe or "access_log off;" not in map_probe:
        fail(f"{path.name} must return a quiet 404 for .map source-map probes")

if failures:
    sys.exit(1)

print("PASS: nginx SPA and LTI embed security headers are wired")
