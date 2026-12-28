# Tracked exceptions and open findings

Status: **living register.** Every accepted risk or deferred fix has an owner, a
status, and the evidence needed to close it. An item closes only when the code or
document that removes it is linked here.

This page is the paper trail for an institutional security review. It does not
replace the detailed pages it references.

## How to use it

- Add a row when a review accepts a risk or defers a fix.
- Name the owner and the next action; do not leave "TBD".
- When an item closes, keep the row, set the status to **Closed**, and link the
  commit or test that proves it.
- Review the open rows at every release.

| SEC-01 | Quick-start installer ran before verifying the tag or lock | High | **Closed** | README now imports the release key, picks the newest stable tag, verifies it, checks out the tag, and runs the supply-chain check before `sudo bash`. |
| SEC-02 | `DATABASE_URL` had a `labuser:labpass` fallback | Medium | **Closed** | The generated compose now requires `DATABASE_URL` and fails loudly when it is unset. |
| SEC-03 | Docker socket exposure | High | **Verified** | Production and development mount `/var/run/docker.sock` only into `docker-socket-proxy` (read-only); the backend uses `DOCKER_HOST=tcp://docker-socket-proxy:2375` on the internal `docker_control` network. |
| SEC-04 | Backend port exposure | High | **Verified** | Backend publishes `127.0.0.1:8000`, not `0.0.0.0`. |
| SEC-05 | Lab container privilege | High | **Verified** | The launcher rejects `privileged`, allow-lists `cap_add` (NET_ADMIN/NET_RAW/SYS_PTRACE only), and applies `no-new-privileges` with a default capability drop. No lab compose declares `privileged` or `SYS_ADMIN`. |

## Operations

| ID | Item | Status | Next action |
|---|---|---|---|
| OP-01 | Guard updates against live class sessions | **Closed** | `deploy-updates.sh` counts active `lab_` networks and prompts; `--force` is required when non-interactive. |
| OP-02 | Automated rollback (`--rollback [path]`) | Partial | Updates now write a compressed `pg_dump` (`db.dump`) and the erasure ledger alongside `.env`/code, and `--list-backups` shows each snapshot with size and whether it has a DB dump. `create_backup` no longer leaks its log output into the captured path. Restore automation is still to do. |
| OP-03 | Canary post-deploy smoke test (`--canary`) | **Closed** | `deploy-updates.sh --canary` and `deploy-inplace.sh --canary` run `lab_harness.py` for `linux-1-1-ssh-service-detection` (override with `OCR_CANARY_LAB`), one run, no rebuild. A failure fails the deploy after warning that containers are up but the spawn/solve path is broken. Verified on dev: the canary passed end-to-end. |
| OP-04 | Egress `--audit` convergence mode | **Closed** | `harden-lab-egress.sh --audit` checks every expected rule with `iptables -C`, lists missing rules, and flags unexpected `OCR-LAB-INPUT` sources; it changes nothing and exits 1 on drift (`--no-fail` to report only). Verified on dev: 85 rules match; an isolated netns reports every rule and exits 1. A systemd timer is deployment-specific and left to the operator. |
| OP-05 | Weak-default secret detector (`--check-secrets`) | **Closed** | `setup-range-server.sh --check-secrets` fails on placeholder values, empty required keys, a non-Fernet `WG_ENCRYPTION_KEY`, and loose modes; `SETUP_TOKEN` is a warning. Tested on dev with weak and clean `.env` files. |
| OP-06 | Shared `ocr-doctor` health check | Open | Extract the overlapping `--status` and `verify_deployment` checks. |
| OP-07 | Log rotation for `deploy.log` / `install.log` | **Closed** | Both scripts rotate at startup above `OCR_LOG_MAX_BYTES` (default 10 MB), keeping `.1`–`.3`; no logrotate dependency or root needed. Verified on dev with a 200-byte fixture. |
| OP-08 | Development deploy aborts before writing state when sudo is absent | Low | **Closed** | `install_systemd_service` checks the unit directory and warns/skips instead of aborting; the write itself is guarded and `systemctl` calls ignore failure. `OCR_SYSTEMD_DIR` makes the path testable; verified writable and non-writable cases on dev. `.update-state` is now written on a sudo-less deploy. |
| OP-09 | Standing CI smoke account on production | Low | Accepted | `ci-smoke` (student, no courses, no completions, no learner data) exists only so the scheduled UI smoke can log in and exercise the deployed SPA. Credentials live in the `UI_SMOKE_USERNAME` / `UI_SMOKE_PASSWORD` repository secrets; creation is recorded as `production.smoke_account_created` in `security_events`. Create or remove the account and the secrets together, never one without the other: the workflow failed green for three weeks after `smoke_tester` was deleted and the secrets stayed. `scripts/ui-smoke.mjs` now fails when a configured login is rejected instead of skipping. |

## Host scripts and runtime

| ID | Item | Severity | Status | Evidence / next action |
|---|---|---|---|---|
| HS-01 | `scripts/deploy-updates.sh` signature order | High | **Audited, fixed** | Fetch → verify tag → checkout verified commit → supply-chain check → apply. Signer fingerprint parsed from the GPG `using ... key` line, checkout bound to the verified tag object, backups mode 700 and pruned, prerelease tags excluded from auto-selection, and the state file records the verified ref/SHA. See [Host script security](HOST-SCRIPT-SECURITY.md#deploy-updates-audit). |
| HS-02 | `scripts/setup-range-server.sh` | High | **Audited, hardened** | Secrets are generated under `umask 077`, the Peer Manager validates binds and subnets, and systemd is hardened. The Compose fallback now pins v5.8.1 with per-arch SHA-256 instead of `latest`. |
| HS-03 | `scripts/install-platform.sh` | High | **Audited, hardened** | Supply-chain check runs before install/update; SETUP_TOKEN design is sound. Fixed the Fernet fallback (now 32-byte urlsafe base64), removed the `labpass` compose default, and corrected the stale JWT comment. |
| HS-04 | `scripts/harden-lab-egress.sh` | High | **Audited, hardened** | Added an IPv6 guard (fails when any Docker network has IPv6 enabled) and a digest-pin warning for the privileged image. Remaining: unknown-subnet discovery is point-in-time; re-run from the VPN firewall unit or fail on out-of-range subnets. |
| HS-08 | Privileged egress image uses a mutable tag | Medium | Open | `scripts/harden-lab-egress.sh` currently runs `opencyberrange/rangebox:full` and `HARDEN_STRICT=1` already fails without an `@sha256:` digest. The canonical `rangebox:lite` image is not published to a reachable registry, so a portable digest cannot be pinned yet; publish and pin the egress image before rollout. |
| HS-09 | Peer Manager systemd unit runs as root | Medium | Prepared | `setup-range-server.sh` now creates `ocr-peer`, runs the unit with `User=ocr-peer`/`Group=ocr-peer` and only `CAP_NET_ADMIN CAP_NET_RAW`, and gives group access only to `/etc/wireguard` and its config. Needs a host test before rollout. |
| HS-05 | systemd units (`ocr-platform.service`, timers) | Medium | Open | Confirm `WorkingDirectory`, `ExecStart`, and environment files point at the verified tree. |
| HS-06 | `docker_manager.py` (about 80% unread) | High | Open | Continue the security review; focus on container creation, mounts, and the Docker socket proxy. |
| HS-07 | 8443 / Kasm noVNC trust boundary | High | Open | Document the origin, certificate, and framing policy; add a test. |
| HS-10 | Non-root images inherit checkout file modes | Medium | **Closed** | `chmod +x` on a mode-660 checkout produces 771, so a non-root user can execute the entrypoint but not read it. RangeBox, `web-3-3`, UbuntuBox, RemnuxBox, and the volatility analyst image now set explicit `0755`/`0644` modes. A live `web-3-3` harness run reproduced the failure (`/bin/bash: /start.sh: Permission denied`) before the fix. |

## Release blockers from the code reviews

| ID | Item | Severity | Status | Evidence / next action |
|---|---|---|---|---|
| RB-01 | `admin.py` async endpoints block the event loop | High | **Closed** | 48 handlers that never awaited are plain `def`, so FastAPI runs their DB/Docker/file work in the threadpool. `impersonate_launch_lab` offloads the RangeBox bridge to an executor; the six genuinely awaiting handlers stay async. `tests/test_admin_handlers.py` pins the heavy set. |
| RB-02 | Middleware decodes the JWT 2–3 times and opens 2–4 DB sessions per request | High | **Closed** | Consent and impersonation middleware now share `request.state.auth_payload`/`auth_revocation_checked`; `get_current_user` reuses the payload. Middleware sessions are path-scoped and cached (wiki frame 30 s, module gate 10 s), not per-request. `tests/test_middleware_efficiency.py` asserts exactly one decode for a GET and a mutating request. |
| RB-03 | `exercise_tester.py` cross-tenant flag disclosure | Critical | **Closed** | Plaintext flags are redacted in `_ev` and before section tracking, so SSE, run journals, and `sections_json` cannot carry `OCR{...}`. Migration `0069_redact_tester_flags` scrubs existing rows. `user_id` overrides are platform-admin only and tenant-checked; a missing harness account falls back to the caller. Denial tests added. |
| RB-04 | `exercise_tester.py` `timeout` command injection | Critical | **Closed** | Step and body timeouts pass through `_coerce_timeout` (int, 1–600) and `_exec_in_tester_sync` coerces again as a backstop. Regression test covers `5; rm -rf /`. |
| RB-05 | Analytics minor exclusion misses `course_pulse_comments` and `survey_responses` | High | **Closed** | Both endpoints filter minors before cohort suppression and aggregation; covered by `test_pulse_comments_exclude_minors` and `test_survey_responses_exclude_minors_and_are_pseudonymous` in `platform/backend/tests/test_analytics.py`. |
| RB-06 | Wiki served same-origin with `unsafe-inline` CSP on internet-facing installs | High | Partial | HSTS, Referrer-Policy, and Permissions-Policy are now present in every generated wiki location, and `server_tokens off` is set. The 14 inline-script hashes across all generated wiki sites are committed and a CI gate fails on drift (`scripts/check-wiki-csp-hashes.py`). Removing `script-src 'unsafe-inline'` is the remaining one-line flip, pending a browser check; `style-src` stays inline. |
| RB-07 | Manual TLS renewal | Medium | Partial | `scripts/check-tls-expiry.sh` reports subject/issuer/expiry and exits 1/2 inside warning/failure windows; `docs/TLS-RENEWAL.md` documents the self-signed origin, edge ACME, and origin ACME paths with a timer example. Renewal itself stays with the certificate source (provider-specific). |
| RB-08 | Backups unencrypted at rest | High | Partial | Off-host GPG path verified end-to-end (encrypt → decrypt → `pg_restore -l`, 2,037 objects) and now fail-closed: a recipient without encryption capability is rejected before the dump, and encryption/empty-ciphertext failures abort. Local snapshots stay plaintext by design; host-volume encryption and a full restore drill remain operator controls. |
| RB-09 | No external monitoring or dead-man switch | Medium | Partial | `scripts/ocr-heartbeat.sh` pings an operator-supplied monitor only while `/api/version` is healthy, so a dead platform stops the heartbeat. `docs/MONITORING.md` lists the daily checks and a systemd timer. The monitor account/alert routing and an external vantage point remain institution-owned. |

## Dependency advisories

| ID | Item | Severity | Status | Evidence / next action |
|---|---|---|---|---|
| DEP-01 | Pillow 13.0.0 CVE-2026-137940 | Low | **Accepted — no fixed release** | `pip-audit` flags the `ImageMath` `INT32_MIN / -1` overflow crash (GHSA-rr9w-vmjp-9cg9); Pillow 13.0.0 is still the latest release with no fix. OpenCyberRange never calls `PIL.ImageMath`; image uploads must match PNG/JPEG/WebP signatures, TIFF/mode-I is rejected, and accepted images are re-encoded to PNG before storage. Re-check and upgrade as soon as upstream publishes a fix. |

## Accepted recommendations

| ID | Item | Status | Next action |
|---|---|---|---|
| AR-01 | `Admin.vue` chunk splitting | Accepted | Split the largest route chunks; keep the bundle budget. |
| AR-02 | Shared-computer session controls (idle lock, autocomplete attrs) | Accepted | Add idle lock and form autocomplete hints. |
| AR-03 | TOTP replay guard | **Closed** | Implemented by migration `0068_mfa_replay_guard` and `mfa.py` step tracking; `tests/test_mfa.py::test_totp_code_cannot_be_replayed` verifies a replayed code is rejected. |
| AR-04 | Legacy-secret encryption migration | Accepted | Plan the re-encryption migration. |
| AR-05 | Passkeys on the Release 6 scope | Accepted | Add to the scope page. |
| AR-06 | TA/mentor course-scoping gap | Accepted | Scope course-staff queries; add a denial test. |
| AR-07 | Break-glass default approval | Accepted | Decide the default; test both paths. |
| AR-08 | YAML/DB drift reporting | Accepted | Add a drift report to CI. |
| AR-09 | First attack/detect pair (kerberoasting → Sysmon hunt) | Accepted | Author the pair with a shared scenario. |
| AR-10 | Cloud track growth | Accepted | Plan the next cloud labs. |
| AR-11 | Absorb review findings into `TENANT-ISOLATION-STATUS.md`, `SECURITY.md`, `BACKUP-RESTORE-TEST.md` | Open | Do it with the next security change. |
| AR-12 | Move the architecture backlog into `RELEASE-6-SCOPE.md` | Open | Fold the list into the scope page. |

## Licensing, legal, and repository

| ID | Item | Status | Next action |
|---|---|---|---|
| LG-01 | Relicence to AGPL-3.0-or-later + CC BY-SA 4.0 | **Blocked** | Written permission from Lewis Heuermann; draft in [UPSTREAM-LICENSE-PERMISSION-REQUEST.md](UPSTREAM-LICENSE-PERMISSION-REQUEST.md). |
| LG-02 | Flag injection before pilot announcements | **In progress** | 238 of 312 rotate; 74 static. See [FLAG-EXPOSURE.md](FLAG-EXPOSURE.md). |
| LG-03 | Entity, insurance, ToS/AUP, minors' privacy template | Open | See [LEGAL-READINESS.md](LEGAL-READINESS.md). |
| LG-04 | CLA grantee to the entity | Open | Incorporation first; then re-paper before external signatures. |
| LG-05 | CLA enforcement gate | Partial | PR checkbox added; CLA-assistant or a status check is the next step. |
| LG-06 | Release-chain CODEOWNERS | **Closed** | `#99`. |
| LG-07 | `GOVERNANCE.md` and `CITATION.cff` | **Closed** | `#99`. |
| LG-08 | Signing-key rotation and revocation procedure | **Closed** | `SECURITY.md#release-signing-key`. |

## Known bypass variables in the host updater

`deploy-updates.sh` has three explicit opt-outs. They are deliberate and logged,
but an operator must never set them on a production host:

| Variable | Effect | Rule |
|---|---|---|
| `ALLOW_UNSIGNED_MAIN=1` | Pulls `main` when no signed tag exists | Development only, with a written reason |
| `ALLOW_UNSIGNED_ZIP=1` | Accepts a ZIP without a signed tag | Controlled offline update only |
| `SUPPLY_CHAIN_STRICT=0` | Allows a missing lock to pass | Never in production |

## Pilot 2 review findings, 30 November 2026

Source: [Code review](CODE-REVIEW-2026-11-30.md) and
[services audit](SERVICES-AUDIT-2026-11-30.md).

| ID | Item | Severity | Status | Evidence / next action |
|---|---|---|---|---|
| CR-01 | Support claim could be overwritten by a second admin | Medium | **Closed** | 5.63.10 returns `409` to a different admin; the holder can re-claim. `tests/test_journey_tickets.py` covers it. |
| CR-02 | `journey_tickets` has service-level tenant filtering only | Medium | **Closed** | `journey_tickets` is in `TENANT_TABLES` (`app/services/tenant_rls.py`, owner `user_id`); `tests/test_tenant_rls.py::test_journey_tickets_derive_tenant_from_the_learner` covers derivation and RLS, and `TENANT-ISOLATION-STATUS.md` now lists all 49 tenant tables. |
| CR-03 | Tool metadata synced on install but not upgrade | Medium | **Closed** | 5.63.10 adds `app.scripts.sync_lab_tools`; the deploy runs it after the backend is healthy. |
| CR-04 | A support ticket can name any lab or session | Low | Open | Impact is noise, not disclosure; rate-limited. Decide between visible-lab validation and an explicit access-help exception, then document the choice. |
| CR-05 | Prebuild lock only covered deploy-started builds | Medium | **Closed** | The lock moved into `prebuild-labs.sh`, shared by manual and deploy runs. |
| CR-06 | Quiz result `id` used the authored key, not the served key | Low | **Closed** | 5.63.10 uses the served question key in `exercise_quiz.py`. |
| OPS-11 | NAS export is read-only, so the workbook has no off-host copy | High | Open | Server-side NFS export. Database backups still reach `ocr-offsite`; the workbook does not. Fix the export and verify `synced workbook`. |
| OPS-12 | Weekly restore drill fails on append-only counts | Medium | **Closed** | `scripts/restore-drill.sh` now accepts `restored <= live` for `APPEND_ONLY_TABLES` (`activity_events`) while requiring exact equality for mutable tables and failing when restored exceeds live; `tests/test_restore_drill.py` drives the real script and covers the three cases (commit `f4efb45d`). |
| OPS-13 | Containers run without memory limits | Medium | **Closed** | `docker-compose.prod.yml` and `docker-compose.dev.yml` set `mem_limit` for DB 8 GB, Valkey 512 MB, backend 2 GB, and frontend 256 MB. Verified live on production and development with `docker inspect`: 8589934592, 536870912, 2147483648, and 268435456 bytes respectively. |
| OPS-14 | DB pool can reach 160 connections before 20 concurrent learners | Medium | **Closed** | Compose defaults are 10 + 10 per worker with `OCR_UVICORN_WORKERS=1`; production `.env` was tuned on 2026-12-27 from 20 + 20 with 4 workers (160 ceiling) to 10 + 10 with 4 workers (80 ceiling) against PostgreSQL `max_connections=100`, and the `v5.65.95` backend was recreated healthy. PgBouncer remains the scale-out option if raising concurrency beyond this budget. |

Key rotation has a bootstrap caveat: the updater reads the public key from the
**current** tree, so a tag signed with a brand-new key cannot be verified until
the new public key is placed on the host. Rotate the key file first, then tag.
