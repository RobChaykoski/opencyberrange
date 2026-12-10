# Release 5.65.31 deliverables

Date: 10 December 2026

An edge-performance and abuse patch. Two nginx changes, both aimed at a class
arriving at once rather than a single visitor.

## Workbook auth caching

Every workbook asset runs an `auth_request` subrequest to `/api/auth/me`: the
HTML page, then each image, stylesheet, and script. A figure-heavy chapter is
dozens of identical backend calls, and a class of thirty multiplies that.

`/_wiki_auth` now sits behind a small proxy cache:

- keyed on the `wiki_session` cookie, so one session never reuses another's
  answer, and a signed-out or rotated cookie is a different key (a miss);
- `200` cached for 30 seconds, `401` for 5 seconds;
- `proxy_cache_lock` collapses concurrent misses for one cookie into a single
  backend call, so thirty students arriving together cost one request, not
  thirty;
- 32 MB cap, 10-minute inactivity flush, temp files off the response path.

The tradeoff is deliberate and bounded: after an account is disabled or a
session revoked, the wiki can keep serving that cookie for at most 30 seconds.
Every other route still validates on each request, and the course-access and
admin subrequests (`/_wiki_course_auth`, `/_wiki_admin_auth`) are **not** cached,
so enrollment and role decisions stay exact.

## Sign-in flood valve

`location = /api/auth/login` now has its own `limit_req` zone at 60 requests a
minute with a burst of 30. The backend remains the authority — it already caps
sign-in at 10/minute per client address, relaxed to 40/minute inside an event
window, after resolving the real client behind the proxy. The edge zone is
sized above both, so it never preempts a shared-NAT classroom or a competition
start; it only refuses a raw flood before a Python worker parses JSON and
touches the database.

## Also

- `scripts/check-nginx-security-headers.py` now asserts the cache zone, the
  cookie cache key, and the login zone in both nginx configs, so a future edit
  cannot silently drop them.
- Corrected a stale comment above `location /assets/` that claimed "no-cache
  during active development" while the config served hashed assets as
  `immutable`.

## Verification

- `nginx -t` passes for both `nginx.conf` and `nginx-ssl.conf` in a throwaway
  `nginx:alpine` container with the real snippets mounted.
- The static nginx check passes.
- Frontend unchanged; 141 tests pass.
- Signed supply-chain lock covers 922 files and 223 lab hashes.

## Deployment

Frontend image only (nginx config). No migration; Alembic stays at
`0081_webauthn`; no lab images change.

## Known, not changed

- `listen 443 ssl http2` logs a deprecation warning on nginx 1.25+. It is
  harmless and the pinned image may predate the `http2 on;` directive, so the
  listener is left as is.
- `frame-src` still permits arbitrary `https:`/`http:` origins for dynamic lab
  targets; that is the documented tradeoff, to narrow only when lab targets
  move behind a same-origin proxy.
