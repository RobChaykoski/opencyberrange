# Backend security and performance review — 22 December 2026

Status: **review completed; recommendations recorded, not implemented.** The
review was performed at commit `5360cd0` (release `5.65.77`, 21 December 2026)
against `platform/backend/app` (324 Python files, about 117,600 lines, 596
routes). Verify counts and paths against the current tree before acting; the
signed tag and `versions.yaml` win.

## Method and limits

Static analysis only: AST scans of the routers plus targeted source reads. No
code was executed against a running system. No profiling, `EXPLAIN` plans, load
tests, pytest run, or dependency audit was run. Counts marked "candidates" are
heuristics and need confirming.

The two scan scripts used are read-only: `route_scan.py` (auth coverage) and
`perf_scan.py` (async/DB/N+1/pagination heuristics).

## Summary

The backend is in better security shape than most projects this size. The main
risk is performance: the app is built so that one slow request can stall
everyone, including live RangeBox desktops.

Top items:

1. **P1 (high)**: 345 `async def` endpoints call the synchronous database
   session on the event loop, with one uvicorn worker by default. The RangeBox
   VNC WebSocket relays run on the same loop.
2. **P2 (high)**: login runs Argon2 (64 MiB, 3 passes) directly on the event
   loop, so a burst of sign-ins stalls the loop.
3. **S1 (medium)**: several unauthenticated endpoints have no rate limit,
   including Open Badges image rendering.
4. **P3 (medium)**: 81 handlers return `.all()` with no pagination hint, and the
   pagination helper is used by only one router.
5. **S2 (medium)**: WebSocket auth still accepts a JWT in the query string as a
   fallback to single-use tickets.

## Security findings

### What looks good

- **Auth coverage.** Of 596 routes, 44 have no detected auth dependency. Every
  one looks intentionally public (login, register, password reset, SSO and LTI
  entry points, certificate and badge verification, setup, public config and
  usage, and the three VNC WebSockets, which authenticate inside the handler).
- **First-run setup** (`routers/setup.py`) requires `SETUP_TOKEN` (constant-time
  compare), is rate limited (3/minute), takes a PostgreSQL advisory lock, and
  refuses to run if any user exists.
- **WebSockets** prefer single-use tickets. The admin VNC relay verifies the
  caller is an admin, the user relay verifies session ownership, and
  impersonation is read-only.
- **Rate limiting** is client-address aware behind trusted proxies only, can use
  Redis (the production compose defaults to it), and passkey login is limited.
- **Request body limits** are per route (10 MB default, larger only for known
  upload routes).
- **Passwords** use Argon2, and JWT configuration rejects short secrets and
  known placeholder values at startup.
- **No dangerous deserialization or execution patterns** in application code
  (no `pickle`, `yaml.load`, `eval`, `shell=True`; the only `__import__` hits
  are in seed scripts).
- **Share tokens** are 256-bit (`secrets.token_urlsafe(32)`).
- **Stable error codes** have begun: `api_errors.py` adds an `X-Error-Code`
  header, exposed through CORS.

### Findings

| ID | Severity | Finding | Fix |
|---|---|---|---|
| S1 | Medium | No rate limit on many public routes: Open Badges (16 routes, including image rendering via `badge_image.py`), public portfolio by token, public competition view, community events, public config. Image rendering and PDF work are CPU-heavy for unauthenticated callers. | Add per-IP limits; cache rendered badge images and public JSON for a short TTL; serve from nginx cache where possible. |
| S2 | Medium | WebSocket auth falls back to a JWT in the `?token=` query string. Tickets exist to keep tokens out of logs, but the fallback keeps the exposure. The JWT path also checks only `is_active` when loading the user. | Remove the JWT fallback once the front end always uses tickets. Apply the same locked/approved checks as the HTTP path to both ticket and JWT paths (the review did not read `validate_ws_ticket`). Strip `token` from nginx access logs meanwhile. |
| S3 | Medium | Access tokens last 24 hours (`JWT_EXPIRATION_HOURS` default 24 in `.env.example` and both compose files) although refresh tokens rotate. Session revocation (`sid`, `security_version`) mitigates theft, but the window is long. | Move to 15 to 60 minutes; the refresh flow already exists. |
| S4 | Low-Medium | Outbound requests in `services/lti.py` (5 call sites: token, JWKS, AGS) have no private-address guard. `sso_flow.py` has an address check but deliberately allows private ranges for on-prem identity providers. URLs are admin-configured, so exploitation needs an admin or a compromised admin account. | Always block link-local and metadata addresses (169.254.0.0/16, fd00:ec2::254), disable redirects, set short timeouts and response size caps. |
| S5 | Low | f-string SQL identifiers in `main.py` startup migrations, `tenant_rls.py`, `erasure.py`, `consent/hooks.py`. Values are bound (`:uid`), and identifiers appear to come from internal registries, but not every source was traced. | Assert identifiers against an allowlist, or quote them with the dialect's identifier preparer. |
| S6 | Low | Several functions use `.all()` on user-controlled collections and export everything (`export_user_data`). Large exports run on the request thread. | Stream or run as a background job. |
| S7 | Info | Previously reported items (compose tests, instructor `course` visibility, `change-me` defaults, Python audit gate, lab `USER`, alerts) were unchanged at `25ac237`. They were not re-checked at `5360cd0`. | Re-run the status check against the latest commit. |

Not reviewed in this pass: the contents of `validate_ws_ticket`, SAML/OIDC code
paths (reviewed previously), the lab Dockerfiles, `instance_identity.py`,
`rangebox_queue.py` beyond the store, and per-object authorization on every
router.

## Performance findings

### What looks good

- **Database pool** is explicit: size and overflow configurable, 5-second pool
  timeout, `pool_pre_ping`, `pool_recycle=300`, with the pool-times-workers
  arithmetic documented in `.env.example`.
- **Scheduler leader election** uses a PostgreSQL advisory lock, so multiple
  workers do not run duplicate jobs.
- **Indexes** are declared widely (269 `index=True`, 109 explicit `Index(...)`
  against 226 foreign keys).
- **`spawn_lab`** correctly uses `run_in_executor` for Docker work.
- Cache and Redis use exists (about 98 mentions).

### Findings

| ID | Severity | Finding | Fix |
|---|---|---|---|
| P1 | High | 417 routes are `async def` and 345 of them call the synchronous SQLAlchemy session (`db.query`, `db.commit`). Each call blocks the event loop. The default is `OCR_UVICORN_WORKERS=1` in both compose files. The RangeBox VNC WebSocket relays run on the same loop, so a slow query or a long report stalls every open desktop. | Change DB-only handlers from `async def` to `def` so FastAPI runs them in its thread pool (197 routes already are). Keep `async` only where the handler awaits something. Then run 2 to 4 workers and set `DB_POOL_SIZE` so `(pool + overflow) x workers` stays under Postgres `max_connections`. |
| P2 | High | `async def login` calls `authenticate_user` directly. Argon2 with `ARGON2_MEMORY_COST=65536` (64 MiB) and `ARGON2_TIME_COST=3` takes roughly 100 to 300 ms of CPU, on the loop. Event start is when many students sign in at once. The same applies to `change_password`, `reset_password`, `disable_mfa` and `delete_my_account` (all `verify_password` in async handlers). | Run hashing with `run_in_threadpool` (or make the handlers `def`). Keep the per-IP limit. Consider a login queue for event bursts. |
| P3 | Medium | 81 route handlers use `.all()` with no limit or pagination hint (for example `list_students`, `get_scoreboard`, `activity_calendar`, `list_labs`, analytics reports, `list_surveys`). `pagination.py` exists, but only one router imports it. Cost grows with user count. | Adopt `paginate()` on list endpoints, with a hard maximum page size; add `limit` caps to analytics queries. Prioritize endpoints reachable by students or called on page load. |
| P4 | Medium | 52 functions run a DB query inside a `for` loop (N+1 candidates). Named in routers: `student_dashboard` (per-course queries), `_build_student_scores`, `instructor_overview`, `get_sessions_health`, `list_vpn_peers`, `verify_certificate`, `get_track`, `discover_labs`. | Batch with `IN (...)` queries or `selectinload`/`joinedload`. Confirm each by counting queries per request (SQLAlchemy echo or `pg_stat_statements`) before rewriting. |
| P5 | Medium | Blocking Docker SDK and file work inside async handlers: `rangebox_status`, `standalone_rangebox_launch/destroy/status`, `rangebox_capacity`, `stop_lab`, `get_spawn_status`, `submit_flag`, `impersonate_launch_lab`, plus `shutil.rmtree` in `delete_own_lab` and `delete_chapter`, file writes in `upload_lab_zip` and `restore_uploaded_backup`. `docker_manager.py` also contains 9 `time.sleep` calls. | Use the same `run_in_executor` pattern `spawn_lab` already has, or make those handlers `def`. |
| P6 | Medium | PDF and image generation (`matplotlib`, `fpdf2`) in request paths: `curriculum.py`, `analytics_report.py`, `capstone_export.py`, `badge_image.py`. | Generate in a background job and cache the result (certificates and badge images rarely change). |
| P7 | Low-Medium | `main.py` has 56 inline `ALTER TABLE` statements that run on every start, and all workers run the lifespan. This slows cold start and makes schema state hard to reason about. Alembic is already a dependency. | Move these into Alembic migrations, and run migrations as a separate deploy step. |
| P8 | Low | Public read endpoints (`public_config`, `public_usage`, leaderboard, certificate verification) recompute each call. | Short-TTL caching (30 to 120 seconds) in Redis or at nginx. |
| P9 | Low | With `pool_pre_ping=True` every checkout adds a round trip. Fine at this scale. | Revisit only if profiling shows it. |

## Suggested order

1. P2 (threadpool the hashing): small change, large effect during events.
2. P1 in the hot paths first: dashboard, labs, rangebox status, scoreboard, then
   the rest. Then raise workers to 2.
3. P5 for the Docker calls.
4. S1 (public rate limits and caching) and S2 (WebSocket token fallback).
5. P3 and P4 with query-count measurements per endpoint.
6. S3 (shorter access tokens), then S4, P6, P7.

## How to verify

- **Measure first.** Add a request timing log and a query counter. Check p95
  latency for the dashboard, lab spawn, and login while 50 students sign in.
- **Event-loop lag.** Log loop lag (a periodic task that records oversleep).
  Before P1 you should see spikes during sign-in bursts or reports. After, they
  should vanish.
- **Load test** (staging only) with a script that signs in 100 test users in 60
  seconds while one holds a RangeBox session; watch for VNC stalls.
- **Database.** Enable `pg_stat_statements`, find the top 20 queries by total
  time, and run `EXPLAIN (ANALYZE, BUFFERS)` on them.
- **Security.** Hit each unauthenticated route 100 times in 10 seconds from one
  address and confirm limiting. Confirm `token=` never appears in access logs.

## Related

- [All-pages skill review and recommendations](ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Student Lab Workspace MVP](../STUDENT-LAB-WORKSPACE-MVP.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
- [Release 6 scope](../RELEASE-6-SCOPE.md)
