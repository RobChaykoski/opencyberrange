# API security labs (OWASP API Security Top 10 2023) — CTF-format content

Source: `docs/API-SECURITY-LABS.md`, `docs/JUICE-SHOP-LABS.md`, and
`platform/backend/app/data/owasp-security-baseline.yaml`. Existing `web-11-*`
labs cover the API path (inventory, BOLA/BFLA, GraphQL, JWT, OAuth, DevSecOps,
containers, Kubernetes, supply chain, ZAP baseline, kubelet). These ten labs fill
the OWASP API Top 10 matrix. Proposed track `web`, level 12, slugs `web-12-1`
through `web-12-10`; targets are the pinned Juice Shop lab or a local mock,
never a public service. Every flag is synthetic and every lab requires the
request, response, impact, and defensive fix as evidence.

## `web-12-1-basket-object-authorization`

**Title:** API1 — Basket Object Authorization · **Track/Level:** web / 12 · **Difficulty:** beginner · **Minutes:** 60 · **Points:** 200 · **Prerequisites:** `web-11-2-api-bola-bfla`
**Flag:** `OCR{basket_id_owner_check_missing}`
**Scenario:** A mock shop API exposes baskets by numeric id. User A can read and modify user B's basket by changing the id. Find the missing object-level authorization check, demonstrate the read and write, and write the fix.
**Objective:** Identify and fix broken object-level authorization on a state-changing API route.
**Environment:** `api-sim:8080` (`/api/baskets/{id}`, `/api/login`, `/api/products`); two synthetic users.
**Tasks:** (1) Enumerate API routes with the OpenAPI fixture; (2) Capture A's basket id and access B's; (3) Prove write impact (add item); (4) Fix: derive basket from session user, server-side ownership check.
**Hints:** (5m) Try sequential IDs with your own token; (20m) Compare response owner field with token subject; (45m) A client-side hidden field is not authorization.
**Test steps:** `curl` login users returns token; Python shows GET B's basket with A's token → `bola_read`; PATCH adds item → `bola_write`; POST finding → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API1 Basket Object Authorization": BOLA/IDOR model; ownership test matrix; 3-question quiz.
**Instructor key:** `/api/baskets/2` returns user B data with user A token; write adds `productId`. Fix: query `basket.id == current_user.id`, return 404 for others, add regression test.
**Alignment:** competencies `APP-002`, `WEB-008`, `WEB-012`, `PROF-003`; NICE `DD-WRL-005`, `PD-WRL-007`, `DD-WRL-003`; ATT&CK `T1190`, `T1565`, `T1078`.
**Defensive takeaway:** Object authorization belongs on the server for every object id, on read and write.

## `web-12-2-token-claims-session-trust`

**Title:** API2 — Token Claims and Session Trust · **Track/Level:** web / 12 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 300 · **Prerequisites:** `web-11-4-jwt-security`
**Flag:** `OCR{jwt_alg_none_or_weak_claim_trust}`
**Scenario:** A mock API accepts JWTs; one route trusts a role claim from the token without verifying signature algorithm and another never checks `exp`. Craft a tampered token from a valid one, access a privileged route, and write validation requirements.
**Objective:** Identify broken authentication and token validation flaws and specify strict JWT validation.
**Environment:** `api-sim:8080` (`/api/auth/token`, `/api/admin`, `/api/me`); synthetic signing keys.
**Tasks:** (1) Decode valid token header/claims; (2) Test algorithm confusion/`alg:none` and expired token; (3) Access admin route with forged role claim; (4) Write validation checklist (alg allowlist, signature, iss/aud/exp, revocation).
**Hints:** (5m) Read the header algorithm; (25m) `alg` must be pinned server-side; (55m) Role claims must come from a trusted issuer and not be client-editable.
**Test steps:** token fixture decoded; Python generates forged token with elevated role → `/api/admin` returns 200 → `forged_admin`; POST validation checklist → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API2 Token Claims and Session Trust": JWT validation table; revocation design; 3-question quiz.
**Instructor key:** Server accepts `alg: none` and ignores `exp`; forge `role: admin`, access `/api/admin`. Fix: `algorithms=["RS256"]` with pinned key, verify `iss/aud/exp`, role from DB/user lookup, short TTL + revocation.
**Alignment:** competencies `APP-008`, `APP-011`, `WEB-007`, `WEB-010`; NICE `DD-WRL-005`, `IO-WRL-005`, `DD-WRL-003`; ATT&CK `T1550.001`, `T1078`, `T1606`.
**Defensive takeaway:** Never trust token claims you have not verified; pin the algorithm, validate claims, and keep tokens short-lived and revocable.

## `web-12-3-mass-assignment-property-exposure`

**Title:** API3 — Mass Assignment and Property Exposure · **Track/Level:** web / 12 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 300 · **Prerequisites:** `web-11-1-api-inventory`
**Flag:** `OCR{role_field_mass_assigned_in_profile_update}`
**Scenario:** A profile update endpoint accepts a JSON body and binds it to the user model. Add a `role` or `isAdmin` property in the update request and escalate. Then fix with an explicit response/request schema allowlist.
**Objective:** Identify mass assignment and excessive data exposure, and fix with schema allowlists.
**Environment:** `api-sim:8080` (`/api/profile`, `/api/profile` PUT, `/api/me`); synthetic accounts.
**Tasks:** (1) Read profile schema from response; (2) Send extra fields including `role`; (3) Show escalation or exposed sensitive fields; (4) Fix with allowlist/Pydantic schema and explicit serialization.
**Hints:** (5m) Compare response fields with editable fields; (25m) Try fields the UI does not show; (50m) A field being readable does not mean it is writable.
**Test steps:** GET profile lists fields; PUT with `role:admin` returns role changed → `mass_assignment`; fixed schema rejects extra fields → `fixed`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API3 Mass Assignment": binding vs allowlist; response projection; 3-question quiz.
**Instructor key:** PUT `/api/profile` binds blindly; adding `role: admin` succeeds; response also leaks `password_hash`/`internal_notes`. Fix: request schema excludes role; response projection includes only safe fields.
**Alignment:** competencies `APP-003`, `WEB-008`, `WEB-009`, `PROF-003`; NICE `DD-WRL-005`, `PD-WRL-007`, `DD-WRL-003`; ATT&CK `T1190`, `T1098`, `T1078`.
**Defensive takeaway:** Treat API input and output schemas as explicit contracts; bind only allowlisted fields and project only needed data.

## `web-12-4-pagination-and-rate-limit-behaviour`

**Title:** API4 — Pagination and Rate-Limit Behaviour · **Track/Level:** web / 12 · **Difficulty:** beginner · **Minutes:** 45 · **Points:** 200 · **Prerequisites:** `web-11-1-api-inventory`
**Flag:** `OCR{unbounded_page_size_and_missing_rate_limit}`
**Scenario:** A public search endpoint accepts an unlimited `page_size` and has no rate limit, letting a learner pull the synthetic user directory quickly. Measure the behaviour, find the missing cap, and write limits with 429 + Retry-After behavior.
**Objective:** Apply pagination caps, resource limits, and correct rate-limit responses.
**Environment:** `api-sim:8080` (`/api/search?page_size=...`, `/api/health`); local synthetic dataset.
**Tasks:** (1) Request page_size values and record row counts/latency; (2) Test burst requests; (3) Identify missing cap and response behavior; (4) Specify capped pagination + per-route rate limit.
**Hints:** (5m) Start at page_size=10 then 1000; (20m) A rate limiter must return 429 and Retry-After; (35m) Cap page_size server-side regardless of client input.
**Test steps:** page_size=10000 returns huge count → `unbounded`; fixed config returns 422 or capped count → `capped`; burst returns 429 → `rate_limited`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API4 Pagination and Rate Limits": pagination patterns; 429 semantics; 3-question quiz.
**Instructor key:** `/api/search` has no `limit` clamp and no limiter; fix max 100 per page, cursor pagination, global limiter with 429/Retry-After.
**Alignment:** competencies `APP-004`, `WEB-012`, `PROF-003`, `PROF-004`; NICE `DD-WRL-005`, `DD-WRL-003`, `PD-WRL-007`; ATT&CK `T1059`, `T1499`, `T1595`.
**Defensive takeaway:** Resource consumption is a security control: cap pages, limit rates, and tell clients when to retry.

## `web-12-5-function-level-authorization-admin-route`

**Title:** API5 — Function-Level Authorization on an Admin Route · **Track/Level:** web / 12 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 300 · **Prerequisites:** `web-11-2-api-bola-bfla`
**Flag:** `OCR{admin_endpoint_missing_role_check}`
**Scenario:** A mock API has an admin route hidden from the UI but still routed; a normal user token can call it directly. Find the route in the API inventory, call it, show the impact, and implement role-based authorization with deny-by-default.
**Objective:** Identify broken function-level authorization and enforce role checks on every route.
**Environment:** `api-sim:8080` (`/api/admin/users`, `/api/admin/settings`, `/api/me`); normal and admin synthetic users.
**Tasks:** (1) Compare OpenAPI routes with UI links; (2) Call admin route with normal token; (3) Read/modify synthetic setting; (4) Add server-side role dependency and test matrix.
**Hints:** (5m) Hidden UI is not security; (20m) Check the route's auth dependency; (45m) Admin role must be checked server-side and tested for both roles.
**Test steps:** normal token GET `/api/admin/users` returns 200 → `bfla`; fixed route returns 403 for normal, 200 for admin → `role_enforced`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API5 Function-Level Authorization": route inventory; RBAC test matrix; 3-question quiz.
**Instructor key:** `/api/admin/settings` has only authenticated dependency; normal user changes banner text. Fix: `require_admin` dependency on router; route-protection test asserts every non-public route has auth dependency.
**Alignment:** competencies `APP-003`, `WEB-008`, `WEB-012`, `PROF-003`; NICE `DD-WRL-005`, `IO-WRL-005`, `PD-WRL-007`; ATT&CK `T1190`, `T1078`, `T1565`.
**Defensive takeaway:** Every route needs server-side function authorization; hiding endpoints in the UI is not access control.

## `web-12-6-sensitive-flow-abuse-review`

**Title:** API6 — Sensitive Flow Abuse Review · **Track/Level:** web / 12 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 300 · **Prerequisites:** `web-12-4-pagination-and-rate-limit-behaviour`
**Flag:** `OCR{password_reset_flow_no_rate_limit_no_owner_binding}`
**Scenario:** A mock password-reset flow accepts unlimited attempts and does not bind the reset token to the requester. Enumerate the flow, show the abuse (synthetic accounts only), and write the flow-hardening requirements.
**Objective:** Review business flows for abuse and add throttling, binding, and audit signals.
**Environment:** `api-sim:8080` (`/api/password/request`, `/api/password/reset`, `/api/auth/login`); synthetic accounts.
**Tasks:** (1) Map flow states; (2) Test request throttling and token binding; (3) Show abuse impact; (4) Write controls: rate limit, token one-time/short TTL, account alerting, no enumeration.
**Hints:** (5m) Read responses for account enumeration; (25m) A reset token should be single-use and bound; (50m) Response times leak valid accounts.
**Test steps:** request reset for unknown vs known user shows distinct response → `enumeration`; reuse token succeeds → `reused_token`; fixed flow rejects reuse and throttles → `hardened`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API6 Sensitive Flow Abuse": flow map; abuse checklist; 3-question quiz.
**Instructor key:** `/api/password/request` returns different messages; reset token reusable and not bounded to email. Controls: uniform response, 1/min per account/IP, token TTL 10 min single-use, alert on sprays.
**Alignment:** competencies `WEB-007`, `WEB-010`, `APP-004`, `SOC-001`; NICE `PD-WRL-001`, `DD-WRL-005`, `IO-WRL-005`; ATT&CK `T1110.003`, `T1078`, `T1190`.
**Defensive takeaway:** Sensitive flows are attack surfaces; throttle them, avoid enumeration, bind and expire tokens, and alert on abnormal patterns.

## `web-12-7-ssrf-outbound-fetch-design`

**Title:** API7 — SSRF and Outbound Fetch Design · **Track/Level:** web / 12 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 400 · **Prerequisites:** `web-2-4-api-enumeration-gauntlet`
**Flag:** `OCR{ssrf_fetch_reaches_local_metadata_endpoint}`
**Scenario:** A mock webhook tester fetches a user-supplied URL. Use it to reach a synthetic internal metadata endpoint on the mock host, read the synthetic flag, then fix with destination allowlist/resolution checks and egress restrictions.
**Objective:** Demonstrate server-side request forgery and design safe outbound fetch.
**Environment:** `api-sim:8080` (`/api/fetch?url=`), synthetic internal service `mock-metadata:8080`; no real metadata endpoint.
**Tasks:** (1) Test normal external-looking URL; (2) Probe localhost/RFC1918/link-local and alternate encodings against mock; (3) Read synthetic metadata flag; (4) Fix: allowlist hosts, re-resolve DNS, block private ranges, egress deny.
**Hints:** (10m) Try URL forms; (35m) The mock metadata service is on the same lab network; (65m) Blocking string "127.0.0.1" is bypassable — resolve and validate addresses plus redirects.
**Test steps:** `/api/fetch?url=http://mock-metadata:8080/latest/meta-data/` returns synthetic metadata → `ssrf`; fixed fetch blocks private target → `blocked`; POST control design → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API7 SSRF": fetch architecture; allowlist/redirect controls; 3-question quiz.
**Instructor key:** Fetch reaches mock metadata and returns flag; fix deny private/link-local after DNS resolution, allowlist webhook hosts, disable redirects, segregate egress.
**Alignment:** competencies `WEB-012`, `APP-004`, `CLD-005`, `NET-015`; NICE `DD-WRL-005`, `PD-WRL-007`, `DD-WRL-003`; ATT&CK `T1190`, `T1552.005`, `T1071`.
**Defensive takeaway:** Never let the server fetch arbitrary destinations; validate resolved address, allowlist destinations, and restrict egress.

## `web-12-8-api-misconfiguration-review`

**Title:** API8 — API Misconfiguration Review · **Track/Level:** web / 12 · **Difficulty:** beginner · **Minutes:** 45 · **Points:** 200 · **Prerequisites:** `web-11-1-api-inventory`
**Flag:** `OCR{verbose_error_and_cors_wildcard_with_credentials}`
**Scenario:** A mock API has suspicious response headers, verbose stack traces, and a permissive CORS policy with credentials. Review responses, locate the misconfigurations, and write the hardened configuration checklist.
**Objective:** Identify API misconfiguration, information leakage, and unsafe CORS.
**Environment:** `api-sim:8080` (`/api/health`, `/api/error`, `/api/data`).
**Tasks:** (1) Review headers and error responses; (2) Observe stack trace and wildcard origin; (3) Determine impact; (4) Write hardened checklist.
**Hints:** (5m) Check `Access-Control-Allow-Origin`; (20m) A stack trace leaks framework/paths; (35m) Wildcard + credentials is invalid/dangerous.
**Test steps:** `/api/error` returns stack trace → `verbose_error`; CORS header shows `*` with credentials true → `cors_bad`; POST checklist → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API8 API Misconfiguration": header review table; error handling policy; 3-question quiz.
**Instructor key:** Error leaks Python traceback; `ACAO: *`, `ACAC: true`; fix generic error with correlation id, explicit origin allowlist, disable unused methods, security headers.
**Alignment:** competencies `APP-001`, `WEB-012`, `WEB-009`, `PROF-003`; NICE `DD-WRL-005`, `DD-WRL-003`, `PD-WRL-007`; ATT&CK `T1190`, `T1595.002`, `T1592`.
**Defensive takeaway:** Misconfiguration is the easy path to information disclosure; fail closed on origins, hide internals, and document safe headers.

## `web-12-9-api-inventory-and-deprecation`

**Title:** API9 — API Inventory and Deprecation · **Track/Level:** web / 12 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 250 · **Prerequisites:** `web-11-1-api-inventory`
**Flag:** `OCR{shadow_v1_endpoint_still_accepts_weak_auth}`
**Scenario:** An OpenAPI inventory is missing a legacy v1 endpoint that still accepts basic auth and exposes user data. Discover the shadow endpoint from traffic logs, add it to the inventory with owner/version, and write a deprecation plan.
**Objective:** Maintain API inventory and lifecycle, and safely retire shadow/deprecated endpoints.
**Environment:** `api-sim:8080` (`/openapi.json`, `/traffic.log`), legacy endpoint `/api/v1/users`.
**Tasks:** (1) Diff traffic routes against OpenAPI; (2) Call shadow endpoint and inspect auth; (3) Add inventory entry with owner/data class/version; (4) Write deprecation plan with consumer notice and sunset.
**Hints:** (5m) Traffic logs reveal unlisted routes; (25m) Basic auth on legacy is the finding; (45m) Deprecation needs a migration path, not immediate deletion.
**Test steps:** Python finds `/api/v1/users` in traffic but not OpenAPI → `shadow_endpoint`; endpoint returns user data with weak auth → `weak_auth`; POST inventory + plan → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API9 API Inventory and Deprecation": inventory fields; deprecation timeline; 3-question quiz.
**Instructor key:** Shadow `/api/v1/users` accepts default basic auth and returns synthetic user list. Plan: inventory, owner, block after notice, migrate clients to `/api/v2/users`, then remove.
**Alignment:** competencies `APP-001`, `APP-003`, `PROF-003`, `PROF-001`; NICE `DD-WRL-005`, `PD-WRL-007`, `DD-WRL-003`; ATT&CK `T1190`, `T1078`, `T1592`.
**Defensive takeaway:** Unknown APIs are unmanaged risk; reconcile traffic with inventory and deprecate legacy paths with notice and verification.

## `web-12-10-unsafe-upstream-consumption`

**Title:** API10 — Unsafe Upstream Consumption · **Track/Level:** web / 12 · **Difficulty:** advanced · **Minutes:** 75 · **Points:** 400 · **Prerequisites:** `web-12-7-ssrf-outbound-fetch-design`
**Flag:** `OCR{upstream_response_trusted_without_validation}`
**Scenario:** A mock service consumes JSON/XML from an upstream partner without size limits, schema validation, or trust checks. Send a crafted upstream response that injects unexpected fields/oversized body through the mock integration, show the impact, and design a safe consumer.
**Objective:** Identify unsafe third-party API consumption and harden with schema validation, limits, timeout/circuit breaker, and trust boundaries.
**Environment:** `api-sim:8080` (`/api/upstream/mock` POST to configure partner response, `/api/sync`); local mock only.
**Tasks:** (1) Inspect consumer behavior; (2) Craft oversized/malformed/extra-field upstream payload; (3) Show impact (e.g., stored extra field or error leak); (4) Write safe-consumption checklist.
**Hints:** (10m) Look at response parsing boundaries; (35m) A partner payload is untrusted input; (60m) Limits + schema + timeout + circuit breaker are the baseline.
**Test steps:** normal sync works; crafted payload changes state or leaks trace → `unsafe_upstream`; hardened config rejects with validation error/limit → `hardened`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `request_response`, `triage_note`, `remediation_fix`. Report questions: which request/response proves the flaw, what is the impact, and which control fixes it?
**Workbook / quiz:** "API10 Unsafe Upstream Consumption": trust boundary diagram; consumer checklist; 3-question quiz.
**Instructor key:** Upstream response with `role` extra field is merged into local object; oversized body consumes memory. Fix: JSON schema validation, field allowlist, body limit, timeout, circuit breaker, verify TLS/hostname.
**Alignment:** competencies `APP-004`, `WEB-009`, `WEB-012`, `APP-022`; NICE `DD-WRL-005`, `PD-WRL-007`, `DD-WRL-003`; ATT&CK `T1190`, `T1195.002`, `T1499`.
**Defensive takeaway:** Third-party APIs are untrusted inputs; validate their payloads, cap size/time, fail closed, and isolate the integration.
