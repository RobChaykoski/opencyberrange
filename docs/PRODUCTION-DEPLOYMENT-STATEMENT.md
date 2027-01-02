# Production deployment statement

**Statement date:** 2 January 2027

This is the authoritative statement for the current production deployment. If
another document disagrees, this page and the signed tag win.

> **Public copy.** Real addresses, hostnames, and deployment accounts are
> replaced with placeholders. The private deployment inventory holds the live
> values. See [`PUBLICATION-METADATA-POLICY.md`](PUBLICATION-METADATA-POLICY.md).

## 5.65.106 deployment verification

Production and development. Release 5.65.106 serializes multi-worker database
startup under one PostgreSQL advisory lock (schema, Alembic, seeds, integrity
ledger, tenant RLS, database invariants, RBAC seed, security-event RLS, and
evidence guard), fixes the `CH_WAF01` workbook link to the published runbook,
and extends the MkDocs link checker to reject links outside a site's docs tree.

| Check | Result |
|---|---|
| `/api/version` | `5.65.106` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.106` on `da3bf88c` |
| Rollback | `pre-v5.65.106` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates green on `da3bf88c` (CI, CodeQL, Image vulnerability scan, OpenSSF Scorecard, Quality checks, Security delta review, Trivy security scan); backend 1,387 passed / 685 DB-skipped locally plus PostgreSQL 17 DB-backed startup-lock, invariant, and crash-cleanup tests passed; ruff clean; frontend 341 passed, lint 0 errors, a11y baseline 562, i18n 6044, build and bundle budget passed; release preflight passed |
| Docs and licence checks | Documentation map 538, links 1,676 files clean, publication audit 0; licence compliance OK; CBOM, simulator SBOM, OpenAPI 556 paths / 624 operations, API manual, and OpenMetadata export current; supply chain 1,025 files / 319 labs signed and verified; generated artefacts and version strings refreshed to 5.65.106; workbook MkDocs build has no `CH_WAF01` missing-target warning |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.106` checked out the signed tag, rebuilt/recreated backend and frontend, rebuilt 21 wiki sites, synced lab tool metadata (updated 0), and started the background changed-lab check; production tracked files are clean at the tag. Development: `DEPLOY_TAG=v5.65.106 bash scripts/deploy-updates.sh --platform` completed (backup `20270102_162550`, 21 wiki sites). Both hosts report `5.65.106` healthy |
| Startup health | Production backend `restarts=0`, healthy, with no startup deadlock or application errors after deploy; development `restarts=0`, healthy |
| Lab discovery | Production: Created 0, Updated 319, validation 319 ok / 0 warnings / 0 errors; registered labs 319 (271 public / 47 course / 1 draft); development database 328 rows including 9 extra draft test rows; terminal `lab_sessions` with missing `stopped_at` 0 on both hosts |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 31 passed / 0 failed / 0 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked) |
| Login and workbook checks | `/login` returns 200; `/wiki/` returns 302 with `Location: /login`; `:8443/wiki/` returns 302; `/assets/config.js` returns 404; `ocr-monitor` reports OK (`issues: []` at 16:44:23Z); `/api/version` returns 200 |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.106> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `da3bf88c` |
| `Publish documentation` workflow | Success on `da3bf88c` |

Human review of the 89 pending competency contracts (82 December 2026
ready-lab contracts plus seven January 2027 integration labs) and unreviewed
integrity-ledger writes remains open; this release did not fabricate or alter
any review decision.

## 5.65.105 deployment verification

Production and development. Release 5.65.105 integrates the two January
Beginning Cybersecurity labs (GoPhish phishing simulation operations and
vishing/voicemail awareness), three optional BunkerWeb edge-WAF labs, two Active
Directory labs, 2027 external-resource evaluation and companion guides, mobile
UX improvements across the platform, RangeBox, Workbook, and Manual-Lite, and
operations fixes for lab discovery columns, terminal session timestamps, health
probes, and source-map log noise.

| Check | Result |
|---|---|
| `/api/version` | `5.65.105` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.105` on `add99569` |
| Rollback | `pre-v5.65.105` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 6 triggered gates green on `add99569` (CI, CodeQL, OpenSSF Scorecard, Quality checks, Security delta review, Trivy security scan); backend 1,381 passed / 684 DB-skipped locally plus 5 DB-backed invariant/crash-cleanup tests passed against disposable PostgreSQL 17; ruff clean; frontend 341 passed, lint 0 errors, a11y baseline 562, i18n 6044, build and bundle budget passed; release preflight passed |
| Docs and licence checks | Documentation map 538, links 1,676 files clean, publication audit 0; licence compliance OK; CBOM, simulator SBOM, OpenAPI 556 paths / 624 operations, API manual, and OpenMetadata export current; supply chain 1,025 files / 319 labs signed and verified; generated artefacts and version strings refreshed to 5.65.105 |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.105` checked out the signed tag, rebuilt/recreated backend and frontend, rebuilt 21 wiki sites, synced lab tool metadata, and ran the background changed-lab-image build (`7/7` new labs built, 312 unchanged); production tracked files are clean at the tag. Development: `DEPLOY_TAG=v5.65.105 bash scripts/deploy-updates.sh --platform` completed (backup `20270102_054723`, 21 wiki sites). Both hosts report `5.65.105` healthy |
| Lab discovery | Production: Created 5, Updated 314, validation 319 ok / 0 warnings / 0 errors; registered labs now 319 (271 public / 47 course / 1 draft). Development: Created 7, Updated 312, validation 319 ok; database has 328 rows including 9 extra draft test rows. Terminal `lab_sessions` with missing `stopped_at` now 0 on both hosts |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 31 passed / 0 failed / 0 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked) |
| Login and workbook checks | `/login` returns 200; `/wiki/` returns 302 with `Location: /login`; `:8443/wiki/` returns 302; `/assets/config.js` returns 404; `ocr-monitor` reports OK (`issues: []` at 06:08:07Z); `/api/version` returns 200 |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.105> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `add99569` |
| `Publish documentation` workflow | Success on `add99569` |

One transient production backend restart occurred on first multi-worker
startup when concurrent integrity-ledger DDL deadlocked; the container
restarted once and has been healthy since. Startup-step serialization under a
single advisory lock and the `CH_WAF01` workbook link target were fixed in
5.65.106. Human review of the 89 pending competency contracts (82 December
2026 ready-lab contracts plus seven January 2027 integration labs) and
unreviewed integrity-ledger writes remains open; this release did not
fabricate or alter any review decision.

## 5.65.104 deployment verification

Production and development. Release 5.65.104 fixes the sign-in route
regression introduced when the rebuilt frontend included `public/login/`
imagery: `/login` and `/login/` now serve the SPA entry point instead of the
image directory's 403, and the `/wiki/` landing location uses named redirects
with a real `Location` header. The wiki generator emits the same blocks on
future rebuilds, and regression checks cover both the nginx configurations and
the generator.

| Check | Result |
|---|---|
| `/api/version` | `5.65.104` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.104` on `4bffca22` |
| Rollback | `pre-v5.65.104` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates green on `4bffca22` (CI, CodeQL, Image vulnerability scan, OpenSSF Scorecard, Quality checks, Security delta review, Trivy security scan); targeted backend hardening tests 18 passed; nginx security-header check passed; ruff clean; release preflight passed |
| Docs and licence checks | Documentation map 532, links 1,660 files clean, publication audit 0; licence compliance OK; CBOM, simulator SBOM, OpenAPI/API capability index, API manual, and OpenMetadata export current; supply chain 1,018 files / 312 labs signed and verified; generated artefacts and version strings refreshed to 5.65.104 |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.104` checked out the signed tag, rebuilt/recreated backend and frontend, rebuilt 21 wiki sites, synced lab tool metadata, and ran the background changed-lab-image check (`No labs to build.`); production tracked files are clean at the tag. Development: `DEPLOY_TAG=v5.65.104 bash scripts/deploy-updates.sh --platform` completed (backup `20261231_210247`, 21 wiki sites). Both hosts report `5.65.104` healthy |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 31 passed / 0 failed / 0 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked) |
| Login and workbook checks | `/login` and `/login/` return 200 with the same SPA HTML as `/` and no-store headers; `/login/login-workspace.webp` returns 200 `image/webp`; `/wiki/` returns 302 `Location: /login` and the followed URL returns 200; `https://127.0.0.1:8443/wiki/` returns 302; `ocr-monitor` reports OK (`issues: []`) after deployment; `/tools/nuclei-scan/` returns 200 on both hosts |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.104> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `4bffca22` |
| `Publish documentation` workflow | Success on `4bffca22` |

Human review of unreviewed integrity-ledger writes and the 82 ready-lab
competency contracts remains open; this release did not fabricate or alter any
review decision.

## 5.65.103 deployment verification

Production and development. Release 5.65.103 ships the publication-safe
OpenMetadata export, an optional advisory-only SOC copilot service and
homelab/external-track guide adapted from `philfunk/cyber-range` (MIT), an
offline template-scoped Nuclei scan planner, event-loop and query-batching
performance work, reconciled lab metadata and security-event request context,
and refreshed login, registration, and password-recovery pages with
privacy-safe product screenshots, WebP brand assets, and updated guest manual
captures.

| Check | Result |
|---|---|
| `/api/version` | `5.65.103` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.103` on `1d3fae68` |
| Rollback | `pre-v5.65.103` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 6 triggered gates green on `1d3fae68` (CI, CodeQL, OpenSSF Scorecard, Quality checks, Security delta review, Trivy security scan); frontend 337 passed; lint 0 errors; a11y baseline 562; i18n 6044; build and bundle budget passed; SOC copilot 15 tests and static policy validation passed; release preflight passed |
| Docs and licence checks | Documentation map 532, links 1,660 files clean, publication audit 0; licence compliance OK; CBOM and simulator SBOM current; OpenAPI 556 paths / 624 operations; supply chain 1,018 files / 312 labs; signed lock verified |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.103` rebuilt/recreated backend and frontend, rebuilt 21 wiki sites, synced lab tool metadata, and ran the background changed-lab-image check (`No labs found to build.`); development: `DEPLOY_TAG=v5.65.103 bash scripts/deploy-updates.sh --platform` completed (backup `20261231_201550`, 21 wiki sites); both hosts report `5.65.103` healthy |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 31 passed / 0 failed / 0 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked) |
| New tool check | `/tools/nuclei-scan/` served with 200 on both hosts; `/login/login-workspace.webp` served with 200 |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.103> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `1d3fae68` |
| `Publish documentation` workflow | Success on `1d3fae68` |

Human review of unreviewed integrity-ledger writes and the 82 ready-lab
competency contracts remains open; this release did not fabricate or alter any
review decision.

## 5.65.102 deployment verification

Production and development. Releases 5.65.101 and 5.65.102 completed the lab
image fleet and fixed the blockers found by exercising labs directly:

- **5.65.102:** desktop image selection now maps Malware labs to REMnux,
  OT/S7comm/Modbus/Metasploit labs to Kali, and every launch matches the panel
  desktop label; `audit-lab-tools.py` shell-quotes Python probes so `snap7` and
  `oletools` are detected (full RangeBox reports **0 missing**);
  `lab_harness.py` passes `/dev/kvm`, sets `LABS_HOST_PATH` for host compose
  runs, waits for unlisted listeners and handles stateful repeat solves; the
  live-memory test reads binary `/proc/*/environ` with `grep -a`.
- **5.65.101:** `RangeBox/Dockerfile` installs `python-snap7` from PyPI because
  Kali rolling dropped the `python3-snap7` apt package.
- **Image fleet:** built `opencyberrange/rangebox:full` (9.9 GB),
  `opencyberrange/ubuntubox:latest` (1.86 GB), and
  `opencyberrange/remnuxbox:noble` (21.1 GB) on both hosts; provisioned
  `ocr-metasploitable2:latest` (5.95 GB), `ocr-ubuntu-memory:latest` (8.09 GB),
  `ocr-network-tap:latest` (15 MB), and `ocr-lab/topology-node:latest`; pulled
  the pinned nginx, OpenWrt and OpenSearch images. The three RangeBox
  post-install warnings are cleared.

| Check | Result |
|---|---|
| `/api/version` | `5.65.102` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.102` on `7aa9234e` |
| Rollback | `pre-v5.65.102` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | Frontend 336 passed, lint 0 errors, build passed; targeted backend 358 passed; RangeBox tool audit 0 missing; live lab harness passed 8/8 selected production labs (`ot-2-1-s7comm-register-access`, `ot-1-3-modbus-gateway-bypass`, `malware-1-1-eicar-triage`, `malware-1-3-ghidra-static-reversing`, `forensics-1-1-windows-memory-volatility`, `forensics-3-1-live-linux-memory`, `metasploit-1-1-workspace-and-modules`, `network-12-6-appliance-segment`); development Playwright walkthrough passed 21/21 checks launching `malware-1-7-embedded-js-worddoc-inetsim` (REMnux RangeBox + network-tap sidecar) and `metasploit-1-1-workspace-and-modules` (Kali RangeBox + Metasploitable 2), plus the earlier 30/30 checks on the two new ready labs; temporary dev account and lab containers cleaned up |
| Docs and licence checks | Documentation map 529, links 1,657, publication audit 0; licences OK; CBOM and simulator SBOM checks OK; OpenAPI/API manual checks OK; supply chain 1,017 files / 312 labs; signed lock verified |
| Deploy | Development: `DEPLOY_TAG=v5.65.102 bash scripts/deploy-updates.sh --platform` completed; production: `bash scripts/deploy-inplace.sh --tag v5.65.102` built backend/frontend and hit a transient Compose recreate error on frontend removal; `docker compose up -d --force-recreate --no-deps frontend` completed cleanly, verified the running frontend image ID equals the rebuilt `ocr-frontend:latest`, rebuilt 21 wiki sites and synced lab tool metadata; both hosts report `5.65.102` healthy |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 31 passed / 0 failed / 0 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked) |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.102> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `7aa9234e` |
| `Publish documentation` workflow | Success on `7aa9234e` |

The Admin → System → Integrity warning currently shows **23 unreviewed writes**
on production (rolling seven-day window) and **7** on development; human admin
review is still required. Pre-existing signed competency-review drift remains
a human re-attestation item; this pass did not fabricate or alter any review
decision.

## 5.65.100 deployment verification

Production and development. Release 5.65.100 fixes the bind mounts used by
the ready-lab simulator exercises. Relative `./containers/...` sources were
resolved by the Docker daemon against the host root and became root-owned
directories under `/labs`, so the simulator failed at startup with
`IsADirectoryError`. All 82 ready-lab simulator compose files plus
`network-2-6-wstunnel-c2-tunneling` and `network-12-6-appliance-segment` now
use `${LABS_HOST_PATH}/<track>/<lab>/...`. `validate_lab_compose()` also
rejects relative bind sources and volume interpolation other than
`${LABS_HOST_PATH}/...`, with regression tests and a catalogue-wide compose
test.

| Check | Result |
|---|---|
| `/api/version` | `5.65.100` on production and development |
| `/health` | Backend health endpoint healthy; database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.100` on `d0385e0e` |
| Rollback | `pre-v5.65.100` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates green on `d0385e0e`; targeted backend 357 passed, ruff clean, `lint_labs` 0 errors / 0 warnings; SQL-safety lint clean; Playwright walkthrough on development passed 30/30 checks across `detection-1-1-windows-event-triage` and `platform-1-1-docker-container-security` (launch, workspace, embedded workbook, invalid-flag rejection, correct-flag celebration); temporary test account and sessions removed |
| Docs and licence checks | Documentation map 529, links 1,657, publication audit 0; licences OK; CBOM and simulator SBOM checks OK; OpenAPI/API manual checks OK; supply chain 1,015 files / 312 labs; signed lock verified |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.100` rebuilt/force-recreated backend/frontend, verified HTTPS, rebuilt 21 wiki sites, synced lab tool metadata, then `discover_labs.py` refreshed 312 lab definitions and the background prebuild refreshed 84/84 changed lab images; development: `DEPLOY_TAG=v5.65.100 bash scripts/deploy-updates.sh --platform` rebuilt 21 wiki sites; both report `5.65.100` healthy |
| Post-install | Production 29 passed / 0 failed / 3 warnings; development 28 passed / 0 failed / 3 warnings; tenant isolation `PASSED` on both (49 tenant tables, 0 leaked); the three known RangeBox base-image warnings remain unchanged |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.100> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `d0385e0e` |
| `Publish documentation` workflow | Success on `d0385e0e` |

The Admin → System → Integrity warning remains **31 unreviewed writes** on
production and **7** on development; an administrator must review them. A
regression test now covers every shipped lab compose file so a relative
bind source cannot silently return in a future ready-lab pack.

## 5.65.99 deployment verification

Production and development. Release 5.65.99 is a small security-hardening
release: markdown sanitisation now uses an explicit HTML-only DOMPurify profile
that forbids forms, style blocks, inline styles, SVG, and MathML; the lab
isolation audit checks declared targets instead of raw lab prose; and
SQL-safety linting handles UTF-8 BOM files with documented `sql-safe`
annotations so the check passes cleanly.

| Check | Result |
|---|---|
| `/api/version` | `5.65.99` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.99` on `9902f3e8` |
| Rollback | `pre-v5.65.99` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates green on `9902f3e8`; frontend 332 passed; local targeted backend 24 passed; lint 0 errors, i18n 6051, a11y 562, build and bundle passed; ruff and SQL-safety lint clean; audit-lab-isolation 0 critical |
| Docs and licence checks | Documentation map 529, links 1,657, publication audit 0; licences OK; CBOM and simulator SBOM checks OK; OpenAPI/API manual checks OK; supply chain 1,015 files / 312 labs; signed lock verified |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.99` rebuilt/force-recreated backend/frontend, verified HTTPS, rebuilt 21 wiki sites, synced lab tool metadata; development: `DEPLOY_TAG=v5.65.99 bash scripts/deploy-updates.sh --platform` rebuilt 21 wiki sites; both report `5.65.99` healthy |
| Post-install | Production 29 passed / 0 failed / 3 warnings; development 28 passed / 0 failed / 3 warnings; tenant isolation `PASSED` on development (49 tenant tables, 0 leaked) |
| Watchdog | `ocr-platform-watchdog` continues to log `platform healthy; no action` every two minutes on both hosts |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.99> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `9902f3e8` |
| `Publish documentation` workflow | Success on `9902f3e8` |

## 5.65.98 deployment verification

Production and development. Release 5.65.98 is a reliability and security
hardening release: it fixes the platform-watchdog single-run lock descriptor
bug so scheduled health recovery runs, scopes data-integrity reviews to their
recorded write window so new unattributed writes reopen the health review, and
hardens unknown-role checks in the frontend role helper.

| Check | Result |
|---|---|
| `/api/version` | `5.65.98` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.98` on `4732c450` |
| Rollback | `pre-v5.65.98` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Watchdog | `ocr-platform-watchdog` now logs `platform healthy; no action` every two minutes on production and development; production also recovered the stack during deployment |
| Tests | All 7 triggered gates green on `4732c450`; local backend 1,707 passed / 4 skipped / 0 failed with PostgreSQL, frontend 331 passed, lint 0 errors, i18n 6051 (baseline updated for four admin review strings), a11y 562, build and bundle passed |
| Security checks | Security delta review PASS; safe URL, nginx headers, CSP hash, privacy exclusion, minor-safe, malware governance, and Windows artifact checks PASS; npm audit 0 vulnerabilities; pip-audit reports Pillow 13.0.0 `CVE-2026-137940` with no fixed release (not reachable in this code, recorded `DEP-01`); Bandit/SQL-safety findings reviewed (validated identifiers/constants, no injection path); `audit-lab-isolation.py` critical reviewed as the offline simulator metadata-proof marker, no real endpoint |
| Docs and licence checks | Documentation map 529, links 1,657, publication audit 0; licences OK; CBOM and simulator SBOM checks OK; supply chain 1,015 files / 312 labs; signed lock verified against release key |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.98` rebuilt/force-recreated backend/frontend, verified HTTPS, rebuilt 21 wiki sites, synced lab tool metadata; development: `DEPLOY_TAG=v5.65.98 bash scripts/deploy-updates.sh --platform` rebuilt 21 wiki sites; both report `5.65.98` healthy |
| Post-install | Production 29 passed / 0 failed / 3 warnings; development 28 passed / 0 failed / 3 warnings; tenant isolation `PASSED` on development (49 tenant tables, 0 leaked) |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.98> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `4732c450` |
| `Publish documentation` workflow | Success on `4732c450` |

The corrected data-integrity review accounting now exposes writes that an older
review had masked: production reports **31 unreviewed writes** (the five OSINT
`labs` updates plus 26 `users` updates after the 22 December review window) and
development reports **7**. These await an administrator's review in
**Admin -> System -> Integrity**; the health warning is expected until that
evidence is reviewed.

A follow-up commit after the tag narrowed `scripts/audit-lab-isolation.py` to
check declared lab target fields (`hostnames` and `topology`) rather than raw
`lab.yaml` prose, so the offline Calico simulator's synthetic metadata-evidence
string is no longer reported as a critical target; regression tests cover both
the real catalogue and a synthetic management-endpoint target.

## 5.65.97 deployment verification

Production and development. Release 5.65.97 adds a cryptography bill of
materials (CycloneDX 1.6 CBOM plus `docs/CBOM.md`), a CycloneDX SBOM for the
shared ready-labs simulator image, updated third-party licence notices and
copies (curl, jq, Python 3, BIND MPL-2.0, refreshed frontend SBOM, active
release key), target-hinted lab session extension (`POST /api/labs/extend`
accepts `session_id` and only extends the caller-owned running session), shared
frontend role helpers, refreshed docs counts and manual references, and the
Release 6.0 rehearsal runbook.

| Check | Result |
|---|---|
| `/api/version` | `5.65.97` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.97` on `44c2f6d9` |
| Rollback | `pre-v5.65.97` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 6 triggered gates green on `44c2f6d9`; CI backend 1,710 passed / 0 failed, frontend 331 passed; local backend 1,027 passed / 683 DB-skipped / 0 failed, lint/i18n 6047/a11y 562/build/bundle passed; OpenAPI/API-manual checks passed; docs map 529, links 1,657, publication audit 0; CBOM and simulator SBOM `--check` passed; licences OK |
| Supply chain | 1,015 files / 312 labs; signed lock verified against release key |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.97` rebuilt/force-recreated backend/frontend, verified HTTPS, rebuilt 21 wiki sites, synced lab tool metadata; development: `DEPLOY_TAG=v5.65.97 bash scripts/deploy-updates.sh --platform` rebuilt 21 wiki sites; both report `5.65.97` healthy |
| About inventory | `about.json` generated_for_release `5.65.97`, 5 SBOM files including `cbom.json` and `ready-labs-simulator.cdx.json`, verified inside both backend containers |
| Post-install | Production 29 passed / 0 failed / 3 warnings; development 28 passed / 0 failed / 3 warnings; tenant isolation `PASSED` on development (49 tenant tables, 0 leaked) |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.97> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `44c2f6d9` |
| `Publish documentation` workflow | Success on `44c2f6d9` |

## 5.65.96 deployment verification

Production and development. Release 5.65.96 adds recovery-code-used security
notifications (a best-effort email with remaining-code count and a prompt to
generate a new set), refreshes backend/frontend dependencies within the
supported-major policy (FastAPI 0.170.1, Uvicorn 0.58.0, SQLAlchemy 2.1.10,
psycopg 3.3.11, pwdlib 0.4.2, bcrypt 5.1.0, python-multipart 0.0.37,
pydantic-settings 2.16.4, email-validator 2.4.0, PyYAML 6.0.5, APScheduler
3.11.4, PyOTP 2.12.5, webauthn 3.1.0, redis 8.2.1, qrcode 8.3.1; frontend
lockfile refresh; dev tools mkdocs-material 9.8.3, ruff 0.17.8), adapts route
auditing to FastAPI 0.170 lazy router contexts, and refreshes About/SBOM/docs.

| Check | Result |
|---|---|
| `/api/version` | `5.65.96` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.96` on `119add09` |
| Rollback | `pre-v5.65.96` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates green on `119add09`; local backend 1,027 passed / 681 DB-skipped / 0 failed, frontend 331 passed, lint 0 errors, i18n 6047, a11y 562, bundle and build passed; npm audit 0; OSV 28 pinned packages 0 advisories; OpenAPI/API-manual checks passed; docs map 527, links 1,655, publication audit 0 |
| Supply chain | 1,006 files / 312 labs; signed lock verified against release key |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.96` rebuilt/force-recreated backend/frontend, verified HTTPS, rebuilt 21 wiki sites, synced lab tool metadata; development: `DEPLOY_TAG=v5.65.96 bash scripts/deploy-updates.sh --platform`; both report `5.65.96` healthy |
| Post-install | Production 29 passed / 0 failed / 3 warnings; development 28 passed / 0 failed / 3 warnings; tenant isolation `PASSED` on development (49 tenant tables, 0 leaked) |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.96> |

| Published artefacts | Result |
|---|---|
| `Publish release` workflow | Success on `119add09` |
| `Publish documentation` workflow | Success on `119add09` |

The production and development `labs` visibility rows were also reconciled with
`lab.yaml` on 28 December 2026: the five `osint-2-*` lab rows are `course`
(production 264 public / 47 course / 1 draft; development keeps extra draft test
rows) so the catalogue matches the minor-safety contract.

## 28 December 2026 verification pass (no release)

A routine post-deployment audit re-checked `v5.65.95` with no code or release
change. Production and development both reported `5.65.95` healthy with the
database up; core OCR containers were healthy; zero failed systemd units;
backend logs for the preceding 24 hours contained no traceback, error, or
exception lines. Production held 312 registered labs and development 321
(development keeps extra test rows); PostgreSQL connections were 37 of 100 on
production and 10 of 100 on development. Container memory stayed inside limits
(production backend 1.03 GiB of 2 GiB, database 222 MiB of 8 GiB, Valkey
25 MiB of 512 MiB, frontend 18 MiB of 256 MiB), disk use was 13% on production
and 23% on development, and production backups ran through 28 December
03:15 UTC with earlier snapshots retained. Timers were active on both hosts
(production `ocr-monitor`, `ocr-platform-watchdog`, `ocr-db-integrity`;
development `ocr-platform-watchdog`, `ocr-db-integrity`).

Local checks: backend `ruff check app` clean; backend pytest 1,026 passed /
679 DB-skipped / 0 failed; frontend Vitest 331 passed; frontend lint 0 errors
(warnings only); i18n budget 6047 passed; a11y baseline 562 passed; bundle
budget passed (largest chunk 535 KB, Admin 304 KB); `npm audit` 0
vulnerabilities; OSV query of the 28 pinned backend packages returned 0
advisories; documentation map 527 documents passed; links 1,655 files clean;
publication audit 0 findings over 312 indexed lab flags. Bandit medium findings
were reviewed and are expected (parameterized SQL fragments, intentional
service directory modes, fixed HTTPS release URLs). Documentation refreshed:
`COUNTS.md` live registered-lab counts (312/321), `LAB-FRESHNESS.md`
regenerated for 312 labs, stale active-count wording in
`NAVIGATION-CONTRACT.md`, `RELEASE-TEST-PLAN.md`, and
`TRACK-NON-TERRESTRIAL-SECURITY.md` corrected, and the
`docs/_project_overview/` pack refreshed to `5.65.95` (API 556 paths / 624
operations, PostgreSQL 17, package-lock-aligned frontend versions). Also aligned
`versions.yaml` with `requirements.txt` and `package-lock.json`, added the
dated-snapshot note to `LAB-TOOL-AUDIT.md`, re-signed the regenerated
`supply-chain.lock.json`, and removed the tracked duplicate
`.onboarding-docs.zip`. Ignored local build and log artifacts were removed; no
runtime release asset or deploy path changed.

A subsequent unreleased dependency refresh on `main` updates the backend pins
within the supported-major policy (FastAPI 0.170.1, Uvicorn 0.58.0, SQLAlchemy
2.1.10, psycopg 3.3.11, pwdlib 0.4.2, bcrypt 5.1.0, python-multipart 0.0.37,
pydantic-settings 2.16.4, email-validator 2.4.0, PyYAML 6.0.5, APScheduler
3.11.4, PyOTP 2.12.5, webauthn 3.1.0, redis 8.2.1, qrcode 8.3.1) and the
frontend lockfile within its declared ranges. cryptography remains 50.0.2
(51.0.1 is a major upgrade for its own wave). The refresh also adapts route
auditing to FastAPI 0.170's lazy included-router contexts, regenerates the
About inventory/SBOMs, and refreshes the overview metadata and signed
supply-chain lock; it is not deployed to the hosts yet. Local verification after
the refresh: 1,026 backend tests passed / 679 DB-skipped, 331 frontend tests
passed, ruff and frontend lint clean, i18n/a11y/bundle budgets passed, `npm
audit` 0 vulnerabilities, OSV 0 advisories across the 28 exact-pinned backend
packages, OpenAPI/API-manual checks passed, and the re-signed supply-chain check
passed (1,006 files / 312 labs).

## 5.65.95 deployment verification

Production and development. Release 5.65.95 integrates the December 2026
ready-lab pack (82 CTF labs; 312 lab definitions, 20 tracks, 301
workbook-mapped labs), fixes standalone RangeBox launch by passing
`OCR_PROXY_CIDR` for the 10.50.x.0/24 network, resolves workbook and theme
contrast plus mobile target affordances, declutters Career GPS and restores
direct Profile tab links, and adds dismissible onboarding highlights with
central notification and highlight preferences. It also adds eight
cohort-readiness OpenCode specialist skills and six track quiz fallbacks.

| Check | Result |
|---|---|
| `/api/version` | `5.65.95` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.95` on `a2a4cf43` |
| Rollback | `pre-v5.65.95` backend (`opencyberrange-backend`) and frontend (`ocr-frontend`) images on production |
| Tests | All 7 triggered gates (CI, Quality checks, CodeQL, Trivy, Security delta review, OpenSSF Scorecard, Image vulnerability scan) plus Publish release and Publish documentation passed on `a2a4cf43`; release preflight passed; content verification: static workbook/simulator 1886/1886, live Docker lab harness 82/82, axe 82 pages 0 violations, API/DB submission e2e 82/82; local frontend suite 331 passed, lint 0 errors, a11y baseline 562 passed, i18n budget 6047 passed, build passed; theme axe 0 serious/critical on 7 key pages locally and 0 failures live on development; affordance audit 117/117 |
| Supply chain | 1006 files / 312 lab hashes; `5.65.95` signed lock and stable integrity manifest |
| Registered labs | Production: `discover_labs.py` created 82 labs and updated 230; validation 312 ok / 0 warnings / 0 errors. Changed lab image prebuild succeeded 82/82 with 230 already up to date |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.95` rebuilt and force-recreated backend/frontend, verified HTTPS, rebuilt the wiki (21 sites), and synced lab tool metadata; development: `DEPLOY_TAG=v5.65.95 bash scripts/deploy-updates.sh --platform` rebuilt 21 wiki sites; both report `5.65.95` healthy |
| Database pool | Production `.env` tuned 2026-12-27 to `DB_POOL_SIZE=10` / `DB_MAX_OVERFLOW=10` with 4 uvicorn workers (80-connection ceiling) against PostgreSQL `max_connections=100`; backend recreated healthy on `5.65.95` (11 connections observed after restart) |
| Tenant isolation | Cross-tenant probe `PASSED` on production and development (49 tenant tables, 0 leaked) |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.95> |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 29 passed / 0 failed / 2 warnings. Runtime checks passed on both hosts |

## 5.65.94 deployment verification

Production and development. Release 5.65.94 adds the additive instructor cohort
overview card on the course Analytics tab, expands quizzes and certification
practice, polishes the ready-lab content pack, and hardens in-place deploys so
the rebuilt frontend image is force-recreated and verified.

| Check | Result |
|---|---|
| `/api/version` | `5.65.94` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.94` on `c5881478` |
| Rollback | `pre-v5.65.94` backend and frontend images on production |
| Tests | CI 4/4 jobs and all triggered gates (Quality, CodeQL, Trivy, Security delta review, OpenSSF Scorecard, Image scan) passed on `c5881478`; release preflight passed; frontend suite 318 passed; new cohort overview tests 4 passed; lint 0 errors; a11y baseline passed; i18n baseline updated for the new component and passed; bundle and build passed; question bank validator PASS (11 pathways / 188 questions); quiz validator PASS (35 banks / 203 questions) |
| Supply chain | 999 files / 230 lab hashes; `5.65.94` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.94` — the new force-recreate and image-equality check ran without manual intervention and production frontend runs the rebuilt `ocr-frontend:latest` image; development: `DEPLOY_TAG=v5.65.94 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.94` healthy |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.94> |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 29 passed / 0 failed / 2 warnings. Runtime checks passed on both hosts |

## 5.65.93 deployment verification

Production and development. Release 5.65.93 adds the ready-labs CTF content
pack for 82 labs across eight batches, expands recognition with 15 planned or
manual achievements (49 catalogue entries total), adds two original
certification practice pathways (Detection Engineering Practice and Space
Systems Security Practice), reconciles active question-bank counts, and aligns
the Release 6 coverage test with the 11 practice pathways.

| Check | Result |
|---|---|
| `/api/version` | `5.65.93` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.93` on `02f3ba74` |
| Rollback | `pre-v5.65.93` backend and frontend images on production |
| Tests | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on `02f3ba74`; release preflight passed; local targeted recognition/quiz/achievement tests 17 passed / 25 DB-skipped; question-bank validator PASS (11 pathways / 176 questions); docs links (1,484 files), documentation map, and publication audit passed |
| Supply chain | 997 files / 230 lab hashes; `5.65.93` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.93`; development: `DEPLOY_TAG=v5.65.93 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.93` healthy. Production frontend was recreated with the rebuilt `ocr-frontend:latest` image (HTTPS 200, HTTP 301 to HTTPS) |
| Runtime data | Backend containers on both hosts load 49 recognition entries and 11 question-bank pathways / 176 questions |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.93> |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 29 passed / 0 failed / 2 warnings. Runtime checks passed on both hosts |

## 5.65.92 deployment verification

Production and development. Release 5.65.92 restarts already-active host timers
after unit installation and makes the database-integrity state and evidence
readable to the deploy-user host check, clearing the remaining failing
post-install check on both hosts.

| Check | Result |
|---|---|
| `/api/version` | `5.65.92` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.92` on `66882af1` |
| Rollback | `pre-v5.65.92` backend and frontend images on production |
| Tests | CI 4/4 jobs, Quality checks, CodeQL, Trivy, Image scan, Scorecard, Security delta review, Publish release, and Publish documentation all passed on `66882af1`; release preflight passed with all 7 triggered gates green; targeted host-unit tests 21 passed and full local backend suite 1,023 passed / 679 skipped (DB-backed); docs links (1,484 files) and OpenAPI export checks passed; Release 6 coverage READY |
| Supply chain | 997 files / 230 lab hashes; `5.65.92` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.92`; development: `DEPLOY_TAG=v5.65.92 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.92` healthy. Production frontend was recreated with the rebuilt `ocr-frontend:latest` image (HTTPS 200, HTTP 301 to HTTPS) |
| Host units | Updated platform and database-integrity units installed on both hosts; watchdog and database-integrity timers are active with next runs scheduled; deploy-user `check-db-integrity-host.sh` passes on both hosts. Development integrity evidence passes after replacing two synthetic demo accounts' plaintext password values with Argon2id hashes |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.92> |
| Post-install | Production 32 passed / 0 failed / 0 warnings; development 29 passed / 0 failed / 2 warnings. Runtime checks passed on both hosts |

## 5.65.91 deployment verification

Production and development. Release 5.65.91 ships actionable API error
guidance, empty-state guidance and single-primary-action cleanup in
TrackDetail/InstructorPanel, the unprivileged Peer Manager unit configuration,
the RB-05 register closure, two live-harness passes on development, the
documentation reconciliation, and the post-install lab-image check fix.

| Check | Result |
|---|---|
| `/api/version` | `5.65.91` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.91` on `e5c0e7a8` |
| Rollback | `pre-v5.65.91` backend and frontend images on production |
| Tests | CI 4/4 jobs, Quality checks, CodeQL, Trivy, Image scan, Scorecard, Security delta review, Publish release, and Publish documentation all passed on `e5c0e7a8`; release preflight passed with all 7 triggered gates green; frontend 314 passed and backend targeted tests passed locally; development live harness passed `linux-1-1-ssh-service-detection` and `network-0-2-dns-basics` |
| Supply chain | 997 files / 230 lab hashes; `5.65.91` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.91`; development: `DEPLOY_TAG=v5.65.91 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.91` healthy; production frontend uses the rebuilt image |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.91> |
| Post-install | Production 31 passed / 1 failed; development 28 passed / 1 failed. Every application check passed (containers, compose, schema, users, backend health, frontend HTTP/HTTPS, prebuilt lab image check). The single failure on both hosts is the known `database-integrity` host timer state, which needs interactive `sudo` to install the updated systemd units. |

## 5.65.90 deployment verification

Production and development. Release 5.65.90 ships the RangeBox theme-token
conversion, a parent-confirmed ready shortcut and debounced resize scaling, the
Suspense route-loading fallback, corrected published lab counts, signed-tag
GitHub Release publishing, and the Python-based post-install health probe.

| Check | Result |
|---|---|
| `/api/version` | `5.65.90` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.90` on `5ed8536a` |
| Rollback | `pre-v5.65.90` backend and frontend images on production |
| Tests | CI 4/4 jobs, Quality checks, CodeQL, Trivy, Image scan, Scorecard, Security delta review, Publish release, and Publish documentation all passed on `5ed8536a`; release preflight passed with all 7 triggered gates green; backend 1,693 passed (4 skipped bash-only) and frontend 309 passed locally; tenant isolation `PASSED` on development |
| Supply chain | 996 files / 230 lab hashes; `5.65.90` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.90`; development: `DEPLOY_TAG=v5.65.90 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.90` healthy; production frontend uses the rebuilt image |
| GitHub Release | <https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.65.90> |
| Post-install | Backend health, schema, users, compose, and frontend checks pass on both hosts. `database-integrity` host state still fails because the updated timer units need a sudo install. Production's zero-lab prebuild check is a validation false negative fixed on main for the next release; development reports 215 buildable labs and 15 shared-image labs as expected. |
| Host units | Installing updated systemd units still requires sudo on each host |

## 5.65.89 deployment verification

Production and development. Cold-boot recovery patch after the 24 December
power outage. The platform watchdog and deployment monitor timers now use
calendar schedules with persistent catch-up, the watchdog service no longer
queues behind `docker.service`, the monitor checks after `ocr-platform.service`,
and Peer Manager waits for `docker.service` before binding the Docker bridge.
Added host-unit invariant tests and re-signed the supply-chain lock.

| Check | Result |
|---|---|
| `/api/version` | `5.65.89` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.89` on `516395e7` |
| Rollback | `pre-v5.65.89` backend and frontend images on production |
| Tests | CI 4/4 jobs, Quality checks, CodeQL, Trivy, Image scan, Scorecard, and Security delta review all passed on `516395e7`; release preflight passed with all 7 triggered gates green |
| Supply chain | 990 files / 230 lab hashes; `5.65.89` signed lock and stable integrity manifest |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.89` (frontend recreated with the same Compose project after Compose left it on the pre-deploy image); development: `DEPLOY_TAG=v5.65.89 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.89` healthy |
| Host units | Updated unit files are present in both `v5.65.89` checkouts; installing the systemd units still requires sudo on each host |

## 5.65.88 deployment verification

Production and development. Adds six ARTEX-reference labs, completes the
evidence-notebook opt-in/opt-out register for all 230 labs, ships Career GPS
v1.2 with evidence tiers, freshness bands, and the opt-in lazy 3D constellation,
and adds Cyber DNA evidence depth.

| Check | Result |
|---|---|
| `/api/version` | `5.65.88` on production and development |
| `/health` | `healthy` after deploy verification |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.88` on `7e38188e` |
| Rollback | `pre-v5.65.88` backend and frontend images on production |
| Tests | CI, Quality, CodeQL, Trivy, Image scan, Scorecard, and Security delta review all passed on `7e38188e`; release preflight passed with all 7 triggered gates green |
| Supply chain | 989 files / 230 lab hashes; `5.65.88` signed lock and stable integrity manifest |
| Registered labs | 230 on production after post-deploy discovery (six new slugs registered) |
| Deploy | Production: `bash scripts/deploy-inplace.sh --tag v5.65.88`; development: `DEPLOY_TAG=v5.65.88 bash scripts/deploy-updates.sh --platform`; both rebuilt 14 wiki sites and report `5.65.88` |

## 5.65.87 deployment verification

Production and development. Manual screenshot and consistency pass: refreshed
the two Career GPS figures and the Edit Exercise, Compose, Create Exercise, and
Disk Management admin modal figures; updated Admin manual wording and links to
the current **Exercise library**, **Platform settings**, and **System health**
labels and routes; aligned Platform settings category and save-button copy,
instructor import/create steps, and the Career GPS fading-signal caption. The
same deployment lineage includes the 5.65.86 admin modal directive binding fix.

| Check | Result |
|---|---|
| `/api/version` | `5.65.87` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.87` on `2575ebe4` |
| Rollback | `pre-v5.65.87` backend and frontend images on production |
| Tests | CI 4/4 jobs green, including frontend 299 tests, backend suite, docs/security regression and compose validation; docs 994 links clean, 107 assets present, documentation register 518 documents, API manual and OpenAPI current, publication audit clean; release preflight passed with all 7 triggered gates green |
| Supply chain | 986 files / 224 lab hashes; `5.65.87` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.87 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.87 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.87` healthy |

## 5.65.86 deployment verification

Production and development. Fixed the admin modal directive bindings in
`Admin.vue` (named close-handler references instead of inline state
assignments) so Create/Edit Track and Level, Disk Management, Create/Edit
Exercise, and Launch As dialogs stay open and close normally. Added a source
guard test for `v-modal-dialog` bindings and targeted screenshot capture
support for Career GPS and admin modals; refreshed the Career GPS figures.

| Check | Result |
|---|---|
| `/api/version` | `5.65.86` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.86` on `7d87be6b` |
| Rollback | `pre-v5.65.86` backend and frontend images on production |
| Tests | frontend 299 passed; lint 0 errors; i18n baseline 5,983/141 and a11y baseline 563/71 passed; build and bundle budget passed; docs, OpenAPI, API manual, publication and supply-chain checks passed; CI 4/4 jobs green and release preflight passed with all 7 triggered gates green |
| Supply chain | 986 files / 224 lab hashes; `5.65.86` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.86 bash scripts/deploy-updates.sh --platform` (apt mirror retry required); production: `bash scripts/deploy-inplace.sh --tag v5.65.86 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.86` healthy |

## 5.65.85 deployment verification

Production and development. Confirmation and prompt migration (frontend P0):
replaced all remaining native `window.confirm()` and `window.prompt()` calls
with the shared `useConfirm()` service and `ConfirmHost`/`ConfirmDialog`.
Confirmations name the object and use danger styling for destructive actions;
prompts use labelled inputs with minimum-length validation; Escape cancels and
focus returns when closed. Export-reason prompts now await the same dialog.
This completes the frontend P0 review items.

| Check | Result |
|---|---|
| `/api/version` | `5.65.85` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.85` on `0bea5af2` |
| Rollback | `pre-v5.65.85` backend and frontend images on production |
| Tests | frontend 298 passed; lint 0 errors; i18n baseline 5,983/141 and a11y baseline 563/71 passed; build and bundle budget passed; docs, OpenAPI, API manual, publication and supply-chain checks passed; CI 4/4 jobs green and release preflight passed with all 7 triggered gates green |
| Supply chain | 985 files / 224 lab hashes; `5.65.85` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.85 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.85 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.85` healthy |

## 5.65.84 deployment verification

Production and development. Modal accessibility and keyboard-control pass:
`v-modal-dialog` now supports a `[data-autofocus]` target and ignores
hidden/inert controls, and the confirmation, command palette, orientation tour,
re-authentication, and pulse survey dialogs use it for initial focus,
Tab/Shift+Tab trapping, Escape close, and focus restoration. GuidedTour no
longer advances on a global Enter keypress. Instructor invite-code copy,
removable course pills, and the Diagnostic Log toggle are native buttons with
accessible labels; i18n and accessibility baselines were lowered.

| Check | Result |
|---|---|
| `/api/version` | `5.65.84` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.84` on `9a2ed23b` |
| Rollback | `pre-v5.65.84` backend and frontend images on production |
| Tests | frontend 291 passed; lint 0 errors; i18n baseline 5,983/141 and a11y baseline 563/71 passed; build and bundle budget passed; docs, OpenAPI, API manual, publication and supply-chain checks passed; CI 4/4 jobs green and release preflight passed with all 7 triggered gates green |
| Supply chain | 981 files / 224 lab hashes; `5.65.84` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.84 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.84 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.84` healthy |

## 5.65.83 deployment verification

Production and development. Frontend privacy, navigation, copy, and
accessibility fixes: the legacy course scoreboard and achievements listing are
restricted to course staff, learner dashboards no longer compute a peer rank,
the command palette opens `/my-evidence`, dead `/studio` navigation was removed
from the instructor panel, Discover/Impact copy matches behaviour, workbook
cards are keyboard-operable, password visibility buttons have accessible names,
and the add-exercises hint no longer advertises removed Studio actions.

| Check | Result |
|---|---|
| `/api/version` | `5.65.83` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.83` on `249ccf79` |
| Rollback | `pre-v5.65.83` backend and frontend images on production |
| Tests | 31 focused backend tests passed against temporary PostgreSQL 17, including 12 scoreboard/achievements privacy regressions; ruff, API manual, OpenAPI export and supply-chain checks passed; CI 4/4 jobs green and release preflight passed with all 6 triggered gates green |
| Supply chain | 978 files / 224 lab hashes; `5.65.83` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.83 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.83 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.83` healthy |

## 5.65.82 deployment verification

Production and development. Moves blocking RangeBox and upload work off the
event loop, adds per-IP limits on remaining public reads, restricts WebSocket
relays to single-use tickets with account-status checks, and reduces the default
access-token lifetime from 24 hours to 1 hour.

| Check | Result |
|---|---|
| `/api/version` | `5.65.82` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.82` on `fb75c628` |
| Rollback | `pre-v5.65.82` backend and frontend images on production |
| Tests | focused backend tests (115) passed against temporary PostgreSQL 17 across badge/wiki/VPN/JWT, competitions, portfolio, RangeBox, workbook, upload, admin, auth and report verification; ruff, docs, publication, migration-safety and OpenAPI checks passed; release preflight passed with all 7 triggered gates green |
| Supply chain | 978 files / 224 lab hashes; `5.65.82` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.82 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.82 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.82` healthy |

## 5.65.81 deployment verification

Production and development. Converts 370 database-only `async def` route
handlers across 42 files to sync FastAPI handlers so they run in the threadpool.
Four helpers awaited by async endpoints remain async; one direct-call test was
updated.

| Check | Result |
|---|---|
| `/api/version` | `5.65.81` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.81` on `9f7ba6f6` |
| Rollback | `pre-v5.65.81` backend and frontend images on production |
| Tests | full backend suite 1,666 passed, 4 skipped against temporary PostgreSQL 17; ruff, docs, publication, migration-safety and OpenAPI checks passed; release preflight passed with all 8 triggered gates green |
| Supply chain | 978 files / 224 lab hashes; `5.65.81` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.81 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.81 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.81` healthy |

## 5.65.80 deployment verification

Production and development. Moves Argon2 password hashing and verification off
the uvicorn event loop for login, registration, password reset/change, MFA
disable, self-service account deletion, admin user creation/reset,
reauthentication, production cutover, and first-run setup. Sync handlers now run
in the FastAPI threadpool; async handlers awaiting other work use
`run_in_threadpool` for hashing. No schema or API contract change.

| Check | Result |
|---|---|
| `/api/version` | `5.65.80` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (no migration change) |
| Signed tag | `v5.65.80` on `951963c5` |
| Rollback | `pre-v5.65.80` backend and frontend images on production |
| Tests | focused auth/session/MFA/setup/admin tests 104 passed against temporary PostgreSQL 17; ruff and docs/publication/migration-safety checks passed; release preflight passed with all 8 triggered gates green |
| Supply chain | 978 files / 224 lab hashes; `5.65.80` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.80 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.80 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.80` healthy |

## 5.65.79 deployment verification

Production and development. Adds the generated route-protection gate (every
OpenAPI `/api` operation must declare an auth/permission dependency or be on the
reviewed 41-entry public-route allowlist) and consolidates legacy startup schema
changes into Alembic revision `0083_inline_schema_parity`. Startup now runs
Alembic immediately after `create_all` under the schema advisory lock and fails
closed in production on migration failure; no inline `ALTER TABLE` statements
remain in `main.py`.

| Check | Result |
|---|---|
| `/api/version` | `5.65.79` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0083_inline_schema_parity` (head) on production and development |
| Signed tag | `v5.65.79` on `6c5a934f` |
| Rollback | `pre-v5.65.79` backend and frontend images on production |
| Tests | full backend suite 1,666 passed, 4 skipped against temporary PostgreSQL 17; focused route/Alembic/config tests passed; ruff passed; migration verified on fresh and simulated older PostgreSQL catalogs; docs links, content alignment, publication audit, onboarding, OpenAPI export, and migration safety checks passed; release preflight passed with all 6 triggered gates green |
| Supply chain | 978 files / 224 lab hashes; `5.65.79` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.79 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.79 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.79` healthy |

## 5.65.78 deployment verification

Production and development. Refreshes the user and admin manual and live
screenshots (including the External learning and credentials page), cleans up
active documentation and `.onboarding-docs`, and records the Student Lab
Workspace MVP plus the all-pages, backend, release-safety, repository-polish,
CI/privacy, compliance/PQC/search, and vector-security-lab recommendations.

| Check | Result |
|---|---|
| `/api/version` | `5.65.78` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` (no migration change) |
| Signed tag | `v5.65.78` on `9b5c6f21` |
| Rollback | `pre-v5.65.78` backend and frontend images on production |
| Tests and checks | release preflight passed with all 6 triggered gates green (CI, CodeQL, Quality checks, Trivy, OpenSSF Scorecard, Security delta review); 1,476 Markdown links clean; 107 doc assets present; publication audit 0 findings; onboarding 9/9; docs register 518 documents; OpenAPI export current; signed lock 976 files / 224 lab hashes; integrity manifest stable |
| Deploy | Development: `DEPLOY_TAG=v5.65.78 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.78 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.78` healthy |

## 5.65.77 deployment verification

Production and development. Adds the Space/NTN track knowledge check for
`ntn-1-1-bus-telemetry-and-commands`, corrects certification and quiz-bank
counts in the documentation, and refreshes Beginning Cybersecurity achievement
wording.

| Check | Result |
|---|---|
| `/api/version` | `5.65.77` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` (no migration change) |
| Signed tag | `v5.65.77` on `5360cd09` |
| Rollback | `pre-v5.65.77` backend and frontend images on production |
| Tests | backend focused tests 63 passed with a temporary PostgreSQL 17 database; ruff passed; frontend 281 passed, build passed; quiz banks 26 valid, question bank 164 items, links clean; preflight passed with all 7 triggered gates green |
| Supply chain | 976 files / 224 lab hashes; `5.65.77` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.77 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.77 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.77` healthy |

## 5.65.76 deployment verification

Production and development. Fixes the admin provisional NICE review queue
(Open now loads draft/unlisted labs by id and unmapped rows no longer offer a
failing Mark reviewed action), adds a System-tab Disk Management button with
host disk usage, prunes older rollback tags while keeping the newest rollback
per repository, and bounds OCR container logs to 10 MB x 3.

| Check | Result |
|---|---|
| `/api/version` | `5.65.76` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` (no migration change) |
| Signed tag | `v5.65.76` on `1e150415` |
| Rollback | `pre-v5.65.76` backend and frontend images on production |
| Tests | backend focused tests 19 passed / 5 DB-skipped; ruff passed; frontend suite, lint, i18n, a11y, and bundle passed; preflight passed |
| Disk cleanup | Production reclaimed ~25 GB (195 GB host from 91% to 78% used; 19 GB to 42 GB free): old backend/frontend rollback tags and obsolete rangebox/metasploitable rollback tags removed; 9.8 GB build cache pruned; newest rollback tags kept |
| Log hygiene | All-time backend/frontend log scan on production and development found 0 flags, JWTs, password hashes/TOTP secrets, passwords, tokens, API keys, or Authorization headers; OCR containers now use bounded json-file rotation (10 MB x 3) |
| Supply chain | 976 files / 224 lab hashes; `5.65.76` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.76 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.76 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.76` healthy |

## 5.65.75 deployment verification

Production and development. Fixes the external-credential delete response to a
bodyless 204 (removing the ASGI `Response content longer than Content-Length`
error), includes the frontend credential/atlas tests, and republishes the
workbook free-training link corrections.

| Check | Result |
|---|---|
| `/api/version` | `5.65.75` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` |
| Signed tag | `v5.65.75` on `6af19102` |
| Rollback | `pre-v5.65.75` backend and frontend images on production |
| Tests | backend credential/migration tests 11 passed / 1 DB-skipped; ruff passed; frontend 281 passed earlier; preflight passed; live dev credential CRUD re-verified with no ASGI error |
| Supply chain | 975 files / 224 lab hashes; `5.65.75` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.75 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.75 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.75` healthy |

## 5.65.74 deployment verification

Production and development. Accessibility follow-up to `5.65.72`/`5.65.73`:
removes the profile menu link's redundant `aria-label` so the UI smoke
`label-content-name-mismatch` is clear. No migration change.

| Check | Result |
|---|---|
| `/api/version` | `5.65.74` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` |
| Signed tag | `v5.65.74` on `b645ad58` |
| Rollback | `pre-v5.65.74` backend and frontend images on production |
| Tests | frontend 277 passed; i18n and a11y baselines passed; preflight passed |
| Supply chain | 975 files / 224 lab hashes; `5.65.74` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.74 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.74 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.74` healthy |

## 5.65.73 deployment verification

Production and development. Lint-gate follow-up to `5.65.72`: exports
`ExternalCredential` through the models package `__all__` so the backend ruff
gate is green. No runtime behavior change and no migration change.

| Check | Result |
|---|---|
| `/api/version` | `5.65.73` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` |
| Signed tag | `v5.65.73` on `55a23676` |
| Rollback | `pre-v5.65.73` backend and frontend images on production |
| Tests | ruff `app` passed; preflight passed; backend migration test passed; unchanged from 5.65.72 verification |
| Supply chain | 975 files / 224 lab hashes; `5.65.73` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.73 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.73 --skip-labs`; both rebuilt 14 wiki sites and report `5.65.73` healthy |

## 5.65.72 deployment verification

Production and development. External learning opportunities and self-reported
credentials mapped into Career Atlas and Career GPS, plus production OIDC
split-horizon routing, UI smoke/a11y fixes, external-link cleanup, and the NTN
release-proof flag step.

| Check | Result |
|---|---|
| `/api/version` | `5.65.72` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0082_external_credentials` |
| Signed tag | `v5.65.72` on `c9e9d968` |
| Rollback | `pre-v5.65.72` backend and frontend images on production |
| Tests | backend 996 passed / 667 skipped (unit suite; migration head test 3 passed after update); frontend 277 passed; lint, a11y baseline, i18n budget, bundle, lab validation, publication audit, content alignment, docs links, OpenAPI/API manual, data dictionary, and Alembic safety gates passed |
| Lab release proof | 224 labs, 0 fail; `flag_demonstrates_objective` 224; `difficulty_evidence` 180 pass / 44 review |
| Feature | 27 curated external learning opportunities mapped to Career Atlas families, tracks, competencies, and 6 proposed Beginning Cybersecurity starter-lab references; learner external-credential CRUD with self-reported labelling, migration 0082, tenant RLS, export/erasure coverage; Career Atlas `2026.3` and navigation contract `1.1` bounded supporting credit |
| OIDC | Production backend resolves the OIDC issuer through the internal reverse proxy (`OIDC_EXTRA_HOST` in the compose override); discovery returned 200 with a trusted certificate |
| Supply chain | 975 files / 224 lab hashes; `5.65.72` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.72 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.72`; both rebuilt 14 wiki sites and both report `5.65.72` healthy |

## 5.65.71 deployment verification

Production and development. Fictional organisations in learner-facing
workbooks, labs, generated data, and fixtures unified under the Trailline name.

| Check | Result |
|---|---|
| `/api/version` | `5.65.71` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.71` on `c976d978` |
| CI | all 7 triggered gates green on `c976d978` |
| Rollback | `pre-v5.65.71` backend and frontend images on production |
| Tests | backend 989 passed / 666 skipped; frontend 277 passed; lint, a11y, i18n, bundle, lab QA, malware governance, publication/docs gates passed |
| Content | Fictional organisations unified as Trailline across workbooks, labs, templates, generated data, and tests; 224 manifests/contracts/outcomes and coverage refreshed; deterministic sample and mirror hashes updated |
| Supply chain | 969 files / 224 lab hashes; `5.65.71` signed lock and stable integrity manifest |
| Deploy | Development: `DEPLOY_TAG=v5.65.71 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.71`; both rebuilt 14 wiki sites |

## 5.65.70 deployment verification

Production and development. Admin settings batch-save fix and passkey sign-in
hardening.

| Check | Result |
|---|---|
| `/api/version` | `5.65.70` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.70` on `df916384` |
| CI | all 7 triggered gates green on `df916384` |
| Rollback | `pre-v5.65.70` backend and frontend images on production |
| Tests | backend 989 passed / 666 skipped; frontend 277 passed; lint, a11y, i18n, bundle, publication/docs gates passed |
| Fix | Admin **Save changes** sends only changed editable settings so the guest allowlist saves; passkey login endpoints are event-aware rate-limited and `/login/begin` no longer discloses credential descriptors |
| Deploy | Development: `DEPLOY_TAG=v5.65.70 bash scripts/deploy-updates.sh --platform`; production: `bash scripts/deploy-inplace.sh --tag v5.65.70`; both rebuilt 14 wiki sites |

## 5.65.69 deployment verification

Production and development. Career GPS 2D charts on the navigation contract.

| Check | Result |
|---|---|
| `/api/version` | `5.65.69` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.69` on `27b19785` |
| CI | all 7 triggered gates green on `27b19785` |
| Rollback | `pre-v5.65.69` backend and frontend images on production |
| Tests | backend 989 passed / 666 skipped; frontend suite passed including 3 new Career GPS chart tests; lint, a11y, i18n, publication/docs gates passed |
| Feature | Position map, route chart, and transfer chart render in the learner Profile Career GPS tab with destination/pace controls, unmeasured and consent-off states |

## 5.65.68 deployment verification

Production and development. Seeds the Non-Terrestrial Systems (`ntn`) track and
OT level 3 so lab discovery imports `ntn-1-1-bus-telemetry-and-commands`, adds
a searchable checkbox picker for the guest lab allowlist, and syncs production
curriculum/question-bank/achievement data.

| Check | Result |
|---|---|
| `/api/version` | `5.65.68` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.68` on `ebe2571b` |
| CI | all triggered gates green on `ebe2571b` |
| Rollback | `pre-v5.65.68` backend and frontend images on production |
| Tests | backend 989 passed / 666 skipped; DB-backed suite against scratch PostgreSQL 1650 passed / 4 skipped; frontend 271 passed; a11y/i18n/lab/docs gates passed |
| Curriculum | production: 14 tracks / 65 levels / 224 labs, NTN lab imported (draft visibility); dev: 17 tracks / 68 levels / 233 labs |
| Data sync | `seed_curriculum`, `discover_labs`, `seed_achievements`, `seed_level_quizzes` run on production; custom achievements 25, level quizzes 4 / 18 questions, question reviews 0 match development |

## 5.65.67 deployment verification

Production and development. Evidence notebook soft-gate rollout expanded from
three pilot labs to 44 labs whose existing assessment criteria require
non-flag work, plus a rollout rubric gate.

| Check | Result |
|---|---|
| `/api/version` | `5.65.67` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.67` on `729510a0` |
| CI | all seven gates green on `729510a0` |
| Rollback | `pre-v5.65.67` backend and frontend images on production |
| Tests | backend 988 passed / 666 skipped; frontend 267 passed; lab lint 0 errors, 224 labs schema-valid; docs, publication, OpenAPI, and Release 6 gates passed |
| Rollout | 44 labs set `analyst_finding_required: true`; every opt-in lab has prompts and a non-flag rubric row; 180 labs remain flag-only pending review |

## 5.65.66 deployment verification

Production and development. Fail-closed guest access settings, course-load
error surfacing, prebuild dismissal persistence, and Forgejo/Authentik/Artifact
Keeper onboarding documentation.

| Check | Result |
|---|---|
| `/api/version` | `5.65.66` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.66` on `9e0830fb` |
| CI | all seven gates green on `9e0830fb` |
| Rollback | `pre-v5.65.66` backend and frontend images on production |
| Tests | backend 986 passed / 666 skipped; frontend 267 passed; docs, OpenAPI, publication, and Release 6 gates passed |
| Notes | Follow-up `3ac36d96` adds the `.forgejo` Artifact Keeper smoke workflow and onboarding docs; no runtime change |

## 5.65.55 deployment verification

Production and development. The RangeBox launch queue.

| Check | Result |
|---|---|
| `/api/version` | `5.65.55` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.55` on `4f889418` |
| CI | all seven gates green on `4f889418` |
| Rollback | `pre-v5.65.55` on production |
| Live check | UI smoke at 5.65.55: 10 checks in chromium, firefox, and webkit, 0 failed |
| API surface | `552 paths / 618 operations` after the three queue endpoints |
| Queue tests | Twelve: order, one ticket per learner, head-only admission, hand-off, reservation clearing, the bound, age-out, the route's 409-with-position, and the hold's freed/exhausted/missing-image cases |
| Not covered | The line state in a browser, and any live pool squeeze. Both require filling the RangeBox pool; the states are proved by logic and backend tests, not seen |

## 5.65.54 deployment verification

Production and development. RangeBox capacity is a bounded hold instead of an
immediate refusal.

| Check | Result |
|---|---|
| `/api/version` | `5.65.54` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.54` on `4f68bb22` |
| CI | all seven gates green on `4f68bb22` |
| Rollback | `pre-v5.65.54` on production |
| Live check | UI smoke at 5.65.54: 10 checks in chromium, firefox, and webkit, 0 failed |
| Hold | `tests/test_rangebox_launch_wait.py`: a slot freeing mid-wait succeeds after two one-second retries; an exhausted wait returns 503 with `Retry-After: 5` and `{in_use, max, retry_after}`; a missing image still fails immediately with 409 |
| Not tested on a live host | Filling the pool would spawn real containers on a shared host; `MAX_CONCURRENT_RANGEBOXES` is derived from free memory, so the fake-manager tests are the evidence |
| Known gap | The lab launch still starts without a RangeBox when at capacity (`rangebox_disabled = True`) instead of waiting |

## 5.65.53 deployment verification

Production and development. The users split finishes: the user-details modal is
its own component. **5.65.49 through 5.65.52 were development-only**; each fixed
a defect the previous one exposed, and this is the first release that ships the
modal.

| Check | Result |
|---|---|
| `/api/version` | `5.65.53` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration) |
| Signed tag | `v5.65.53` on `e5939523` |
| CI | all seven gates green on `e5939523` |
| Rollback | `pre-v5.65.53` on production |
| Live check | UI smoke at 5.65.53: 10 checks in chromium, firefox, and webkit, 0 failed |
| Admin capture | Development: **9 of 9 surfaces** — 7 System sub-tabs, users table, details modal; the modal renders with its backdrop, badge row, four stat cards across, and the two-column Account / Active sessions grid |
| Chain | 5.65.49 styles missing → 5.65.50 base rules → 5.65.51 `v-modal-dialog` invoked the handler and closed the dialog → 5.65.52 element rules → 5.65.53 `.modal.modal--xlarge` restores 1100 px |
| Guards added | The capture requires the overlay to cover the viewport and screenshots it; a component test asserts the dialog does not emit `close` on render; `Admin.vue` 13,234 → 12,870 lines |

## 5.65.48 deployment verification

Production and development. Seventh `system` tab slice: the shell, plus the
admin capture path that makes before/after verification possible.

| Check | Result |
|---|---|
| `/api/version` | `5.65.48` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.48` on `128699cc` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `128699cc` |
| Rollback | `opencyberrange-backend:pre-v5.65.48`, `ocr-frontend:pre-v5.65.48` on production |
| Live check | UI smoke on production at 5.65.48: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Admin capture | Development, real browser, TOTP-logged-in administrator: **before** (5.65.47) 7/7 sub-tabs, **after** (5.65.48) 7/7 sub-tabs, no page errors in either run. Screenshots held outside the repository |
| Panel verification | Five component tests: default health panel, one panel per sub-tab, the module gates hiding the tester and stress tabs, `notify` forwarding, and the selected sub-tab surviving a remount |
| Tests | 232 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with 8 moved strings |
| Scope | Frontend only; `Admin.vue` 13,283 → 13,234 lines and no System view code remains |

### Admin capture identity

The gate that blocked before/after verification since 5.65.41 is closed on
development without an exemption: `platform/frontend/scripts/admin-enroll.mjs`
enrolled the existing `dummyadmin` account in TOTP (the restricted session may
reach enrollment; the seed is stored outside the repository), and
`platform/frontend/scripts/admin-capture.mjs` logs in with a computed code,
acknowledges the privacy dialog, and fails when a sub-tab does not render.
Production is untouched: its administrators remain MFA-gated with no stored
seed, and the capture account exists only on development.

## 5.65.47 deployment verification

Production and development. Sixth `system` tab slice: the exercise tester
extracted around a shared run, because the Exercises tab's quick-test row shows
the same run.

| Check | Result |
|---|---|
| `/api/version` | `5.65.47` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.47` on `4517a18a` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `4517a18a` |
| Rollback | `opencyberrange-backend:pre-v5.65.47`, `ocr-frontend:pre-v5.65.47` on production |
| Live check | UI smoke on production at 5.65.47: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Panel verification | Six panel tests (catalogue and saved results, search and track filters, a full run with streamed lines, cancel, the report clearance reason, Clear Output) and three composable tests (reattach a single-lab run and set `quickTestSlug`, start a quick run, refuse an empty selection). No live run: starting one spawns lab containers |
| Deployed markup | The served `Admin-*.js` on both hosts contains `tester-lab-picker` and `ocr-exercise-tester`, so the extracted panel and the shared terminal label are in the deployed bundle |
| Tests | 227 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with 32 moved strings |
| Scope | Frontend only; `Admin.vue` 13,751 → 13,283 lines |

## 5.65.46 deployment verification

Production and development. Fifth `system` tab slice: the stress tester
extracted, with its poll reattaching on mount and cleared on unmount.

| Check | Result |
|---|---|
| `/api/version` | `5.65.46` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.46` on `884471ea` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `884471ea` |
| Rollback | `opencyberrange-backend:pre-v5.65.46`, `ocr-frontend:pre-v5.65.46` on production |
| Live check | UI smoke on production at 5.65.46: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Panel verification | Eight component tests: last-run restore with the level-3 warning, reattachment to an active run, a full run with streamed lines and results, cancel, the PDF clearance reason, cleanup behind a confirmation, the level-4 warning, and the timer cleared on unmount. No live level-3/4 run: that spawns real containers and is disruptive |
| Tests | 218 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with 47 moved strings |
| Scope | Frontend only; `Admin.vue` 14,058 → 13,751 lines |

## 5.65.45 deployment verification

Production and development. Fourth `system` tab slice: backups extracted, and
the software-integrity panel's missing `v-if` restored.

| Check | Result |
|---|---|
| `/api/version` | `5.65.45` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.45` on `5bc5cb21` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `5bc5cb21` |
| Rollback | `opencyberrange-backend:pre-v5.65.45`, `ocr-frontend:pre-v5.65.45` on production |
| Live check | UI smoke on production at 5.65.45: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Defect fixed | `AdminSystemSoftwarePanel` lost its `v-if` in 5.65.41, so the software-integrity view rendered under every System sub-tab from 5.65.41 to 5.65.44. The gate is present once in the deployed tag's `Admin.vue`; the panel now fetches only when Software is selected |
| Panel verification | Nine component tests: list load with sizes, failed load, create-then-refresh, the download reason gate, a download with the reason, restore behind two confirmations, delete behind a confirmation, upload with `restore_now`, and the heatmap's cells, labels, and count. No live restore: a restore replaces the database, so the destructive paths were exercised in tests only. No before/after screenshot: both production administrators are MFA-gated |
| Tests | 210 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with 31 moved strings recorded in the baseline |
| Scope | Frontend only; `Admin.vue` 14,620 → 14,058 lines |
| Deployed markup | The served `Admin-*.js` contains the backups panel's heatmap and upload strings; the tag checkout on both hosts is `v5.65.45` |

## 5.65.44 deployment verification

Production and development. Third `system` tab slice: health and metrics are
their own components, and the release check is shared through
`useReleaseCheck()`.

| Check | Result |
|---|---|
| `/api/version` | `5.65.44` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.44` on `1a1af46a` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `1a1af46a` |
| Rollback | `opencyberrange-backend:pre-v5.65.44`, `ocr-frontend:pre-v5.65.44` on production |
| Live check | UI smoke on production at 5.65.44: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Panel verification | Fifteen component tests: the health fetch set, rendered status items with details and commands, the all-green inline state, `status-loaded`, `open-integrity`, the release panel and upgrade-path toggle, a failed HA check, the exposed refresh; metrics: default window, eight cards and values, sparkline points, window change, sample-then-reload, failed load, and one timer started and cleared. No before/after screenshot: both production administrators are MFA-gated |
| Tests | 201 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with 24 moved strings recorded in the baseline |
| Scope | Frontend only; `Admin.vue` 15,316 → 14,620 lines |
| Development deploy | `DEPLOY_TAG=v5.65.44 bash scripts/deploy-updates.sh --platform` as the deploy user; the systemd write is skipped without root and the running platform is unaffected (OP-08) |
| Production deploy | `bash scripts/deploy-inplace.sh --tag v5.65.44`, preceded by a dry run; wiki rebuilt (14 sites) and lab tool metadata current |

## 5.65.43 deployment verification

Production and development. Second `system` tab slice: data integrity is its
own component, with its own state.

| Check | Result |
|---|---|
| `/api/version` | `5.65.43` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.43` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `06ea2a88` |
| Rollback | `opencyberrange-backend:pre-v5.65.43`, `ocr-frontend:pre-v5.65.43` on production |
| Live check | UI smoke on production at 5.65.43: 10 checks in each of chromium, firefox, and webkit, 0 failed |
| Panel verification | Seven component tests cover the summary, the metrics, a form only for unreviewed rows, both validation gates, the successful POST and refetch, the failed load, and the header refresh. No before/after screenshot: both production administrators are MFA-gated, so the admin panel was not opened manually. Markup and styles moved verbatim |
| Tests | 186 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 with the 46 moved strings recorded in the baseline |
| Scope | Frontend only |

## 5.65.42 deployment verification

Production and development. A CI-truth patch: the scheduled UI smoke now fails
instead of reporting a skip as success, and the software-integrity banner keeps
its label and count apart.

| Check | Result |
|---|---|
| `/api/version` | `5.65.42` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.42` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on `a714e0b5` |
| Rollback | `opencyberrange-backend:pre-v5.65.42`, `ocr-frontend:pre-v5.65.42` on production |
| Live check | UI smoke on production at 5.65.42: 10 checks in each of chromium, firefox, and webkit, 0 failed — the first scheduled run in three weeks that actually exercised the deployment |
| Smoke identity | New `ci-smoke` student account (no courses, completions, or learner data); approval recorded as `production.smoke_account_created`; the stale `UI_EXPECTED_VERSION=2.6.0` variable deleted |
| Banner | The scoped rule is present in the deployed `Admin-*.css` on both hosts. No before/after screenshot: both production administrators are MFA-gated, so the admin panel was not opened manually. The gap is CSS, not markup, so a formatter cannot reintroduce it |
| Tests | 179 frontend tests pass; lint reports 0 errors; UI-string budget unchanged at 5937 |
| Scope | CI script and lock, one frontend component, one production account |

## 5.65.41 deployment verification

Production and development. First slice of the `system` tab extraction.

| Check | Result |
|---|---|
| `/api/version` | `5.65.41` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.41` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.41`, `ocr-frontend:pre-v5.65.41` on production |
| Live check | System → Software on development, before and after: the panel rendered "Verified — 223 of 223 labs checked against release 5.65.41" with the build revision, image id, digest, and issue table. A pixel comparison shows 0.25% of pixels differ, confined to the `Checked` timestamp and the sub-tab highlight — both expected to change on every visit |
| Tests | 179 frontend tests pass; the UI-string budget is unchanged at 5937 |
| Scope | Frontend only |

## 5.65.40 deployment verification

Production and development. Repository and CI configuration: a tenancy ADR, an
API contract gate, and one owner for dependency updates.

| Check | Result |
|---|---|
| `/api/version` | `5.65.40` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.40` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.40`, `ocr-frontend:pre-v5.65.40` on production |
| New gate found a real gap | The first run of the contract check failed: `openapi.json` was stale. It had never been verified in CI, which is why the 5.65.39 manual regeneration was needed after the fact |
| Gate corrected | The check compared the whole document, so the release stamp alone would fail every version bump. It now compares the contract and reports a version mismatch as a note; `openapi.json` is regenerated at 5.65.40 |
| API types | Generated in CI from the exported document and gitignored, so the repository does not carry a 903 KB build artefact |
| Dependency bots | Renovate owns version updates; Dependabot is security-only across eight ecosystems |
| Scope | Repository configuration and documentation; no runtime behaviour changed |

## 5.65.39 deployment verification

Production and development. Risk ownership in the threat register, and four
security signals on the health view.

| Check | Result |
|---|---|
| `/api/version` | `5.65.39` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.39` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.39`, `ocr-frontend:pre-v5.65.39` on production |
| Live check | Admin → System → Health rendered the card from the real endpoint as an MFA administrator: failed MFA 17 of 38 sign-ins (447.4 per 1,000, amber), revocation p95 103.44 ms over 23 checks, wiki auth 0.07 subrequests/min, pool saturation 0 |
| Note on the MFA rate | The 447/1,000 figure is real but inflated: the sign-ins in that 24-hour window are almost entirely this release's own verification logins, several of which failed on purpose |
| Tests | 5 backend counter tests, 3 frontend card tests; 179 frontend tests in total |
| Scope | Backend and frontend |

## 5.65.38 deployment verification

Production and development. A load baseline, and the overload behaviour it
justified. Full numbers are in `docs/LOAD-TEST-BASELINE.md`.

| Check | Result |
|---|---|
| `/api/version` | `5.65.38` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.38` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.38`, `ocr-frontend:pre-v5.65.38` on production |
| Baseline, 20 VUs | 1,348 requests in 30 s, no errors; p95 875 ms (`/auth/me`), 484 ms (`/courses`), 219 ms (`/labs`), 1,359 ms (`/dashboard/student`) |
| Before the fix, 40 VUs | no completed requests; 30 s pool waits, then `QueuePool limit of size 16 overflow 16 reached` |
| After the fix, 40 VUs | 853 completed requests in 25 s, 8 errors; p95 5.8 s (`/auth/me`), 954 ms (`/courses`), 1.6 s (`/labs`), 3.6 s (`/dashboard/student`) |
| Error shape | The eight failures are the fail-closed revocation path answering 503; no 500s and no stack-trace-only responses |
| Capacity | Unchanged by design; the doc records the pool ceiling and the PgBouncer/multi-worker options for a 200-learner deployment |
| Tests | 2 new backend tests for the 503 handler; the full backend suite runs in CI |

## 5.65.37 deployment verification

Production and development. The edit-user modal is its own component and the
users tab's dead styles are gone.

| Check | Result |
|---|---|
| `/api/version` | `5.65.37` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.37`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.37`, `ocr-frontend:pre-v5.65.37` on production |
| Live check | Opened the edit modal for a real account on development at 1440×900 before and after the release: the two captures are **pixel-identical** (0 of 1,296,000 pixels differ), so the extraction preserved rendering exactly |
| Tests | 176 frontend tests pass, including 7 for the new component |
| Scope | Frontend only |

## 5.65.36 deployment verification

Production and development. Account deletion now uses a dialog with a typed
confirmation instead of `window.prompt`.

| Check | Result |
|---|---|
| `/api/version` | `5.65.36` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.36`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.36`, `ocr-frontend:pre-v5.65.36` on production |
| Live check (dev) | A disposable account was created through the admin API, found in the Users tab, and deleted through the dialog: the confirm button stayed disabled for `ocr_delete_pro`, enabled on the exact name, and after confirming the row disappeared, the empty state showed, and the account was gone from `GET /api/admin/users` |
| Tests | 169 frontend tests pass, including 6 for the dialog |
| Scope | Frontend only |

## 5.65.35 deployment verification

Production and development. The admin users table is its own component.

| Check | Result |
|---|---|
| `/api/version` | `5.65.35` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.35`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.35`, `ocr-frontend:pre-v5.65.35` on production |
| Live check | Signed in on development as an MFA-enrolled administrator and opened Admin → Users at 1440×900. A pixel comparison against the 5.65.34 capture shows the same layout, rows (25 of 166), badges, filters, and pagination; the differences are the intended full-width search field and live data (one account's role and the relative sign-in labels changed between captures) |
| Tests | 163 frontend tests pass, including 9 for the new component |
| Scope | Frontend only |

## 5.65.34 deployment verification

Production and development. This covers `5.65.33` as well: it was deployed to
development only, because verifying it exposed the defect fixed here.

| Check | Result |
|---|---|
| `/api/version` | `5.65.34` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in these releases) |
| Signed tags | `v5.65.33` (dev only) and `v5.65.34` |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on both tagged commits |
| Rollback | `opencyberrange-backend:pre-v5.65.34`, `ocr-frontend:pre-v5.65.34` on production |
| Defect found | 5.65.33 published the wiki with a builder image from seven days earlier: `seed_workbook` ran `compose run` without building first, so the step reported success and changed nothing |
| Fix | `seed_workbook` builds the builder image before running it, matching `deploy-inplace.sh`, and warns but continues if that build fails |
| When the fix applies | The deployed dev script carries it, but a running `deploy-updates.sh` executes the copy it started with, so the step first runs on the next development deploy. The same sequence run by hand rebuilt the image (`ocr-wiki-builder:latest`, 2 minutes old) and published the hints, which is what the counts below measure |
| Wiki hints, measured | 75 content images across 74 pages: 74 first-figure eager, 1 lazy, 0 unhinted. The other ~8,400 `<img>` tags are the site mark in page chrome, one cacheable URL |
| Scope | Wiki builder and deploy script; no application code |

## 5.65.32 deployment verification

Production and development. A frontend navigation patch: a lazy route's chunk
starts downloading on pointer or keyboard intent.

| Check | Result |
|---|---|
| `/api/version` | `5.65.32` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.32`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.32`, `ocr-frontend:pre-v5.65.32` on production |
| Live browser check (dev) | Hovering the sign-in page's "Forgot password" link started `ForgotPassword-CPKgz2XI.js` with no click; the click then navigated normally; a `target="_blank"` link prefetched nothing |
| Tests | 154 frontend tests pass, including 13 new prefetch tests; production build and eslint clean |
| Scope | Frontend only |

## 5.65.31 deployment verification

Production and development. An nginx edge patch: the per-asset workbook auth
subrequest is cached, and sign-in is rate-limited at the edge.

| Check | Result |
|---|---|
| `/api/version` | `5.65.31` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.31`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.31`, `ocr-frontend:pre-v5.65.31` on production |
| Config syntax | `nginx -t` passes for `nginx.conf` and `nginx-ssl.conf` in a throwaway `nginx:alpine` container with the real snippets |
| Wiki auth cache | Proven against a stub backend: three page loads with one cookie produce one backend call (MISS, HIT, HIT), and `$upstream_http_*` stays populated on a HIT so the `X-Wiki-Frame-Ancestor` capture survives |
| Live cache behaviour | On development, signing in over nginx returned 200, `/wiki/range/netfor/` returned 200 for that cookie, five loads took 33 ms then 6–7 ms each, and the cache held exactly one new entry for the cookie. Anonymous requests still 302 to `/login` |
| Sign-in limit | `limit_req` zone on `/api/auth/login` at 60 r/min, burst 30 — above the backend's 10/min per-address allowance (40/min in an event), so a shared-NAT classroom is unaffected |
| Uncached | `/_wiki_course_auth` and `/_wiki_admin_auth` remain uncached so enrollment and role checks stay exact |
| Tests | Frontend unchanged, 141 tests pass; the static nginx check now asserts both controls |
| Scope | Frontend image only |

## 5.65.30 deployment verification

Production and development. A frontend authentication patch: recovery codes are
reachable from Profile → Security with one-time display, download, and
acknowledgement.

| Check | Result |
|---|---|
| `/api/version` | `5.65.30` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.30`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.30`, `ocr-frontend:pre-v5.65.30` on production |
| Recovery codes | Generate, one-time panel with expiry, text-file download, required acknowledgement before Done; backend reauth, hashing, single-use, TTL, and rotation unchanged |
| Tests | 141 frontend tests pass |
| Scope | Frontend only |

## 5.65.29 deployment verification

Production and development. A frontend session patch: open tabs revalidate the
account identity instead of trusting the sign-in snapshot forever.

| Check | Result |
|---|---|
| `/api/version` | `5.65.29` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.29`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.29`, `ocr-frontend:pre-v5.65.29` on production |
| Behaviour | `/auth/me` runs at start, every five minutes, and when a tab returns after a minute; hidden tabs do not poll; 401 handling stays with the interceptor |
| Tests | 141 frontend tests pass |
| Scope | Frontend only |

## 5.65.28 deployment verification

Production and development. A frontend admin refactor: the user Import/Export
panel is its own async component, and import confirmation uses ConfirmDialog.

| Check | Result |
|---|---|
| `/api/version` | `5.65.28` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.28`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.28`, `ocr-frontend:pre-v5.65.28` on production |
| Tests | 141 frontend tests pass, including the panel expansion test |
| Scope | Frontend only |

## 5.65.27 deployment verification

Production and development. A frontend admin patch: the Needs attention landing
is the default admin view, and the legacy stats strip is hidden on it.

| Check | Result |
|---|---|
| `/api/version` | `5.65.27` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.27`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.27`, `ocr-frontend:pre-v5.65.27` on production |
| Admin landing (dev) | Loaded `/admin` as a temporary MFA-enrolled administrator: six cards rendered, Overview was the active group, and the duplicate stats strip was gone. The account was reverted afterwards |
| Tests | 140 frontend tests pass |
| Scope | Frontend only |

**5.65.26 was development-only.** The landing rendered, but the legacy stats
strip still appeared above it; 5.65.27 hides it on that tab and supersedes the
release.

## 5.65.25 deployment verification

Production and development. A frontend reliability patch: a global error
boundary and an uncaught-error handler.

| Check | Result |
|---|---|
| `/api/version` | `5.65.25` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.25`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.25`, `ocr-frontend:pre-v5.65.25` on production |
| Error boundary | Unit test mounts a child that throws and asserts the recovery panel and the healthy slot path; 138 frontend tests pass |
| Scope | Frontend only |

## 5.65.24 deployment verification

Production and development. A multi-tab authentication patch: one refresh
leader across tabs, token adoption instead of concurrent rotation, and
impersonation containment for newly opened tabs.

| Check | Result |
|---|---|
| `/api/version` | `5.65.24` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.24`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.24`, `ocr-frontend:pre-v5.65.24` on production |
| Two-tab race (dev) | With both tabs' access token invalidated at once, both stayed on the dashboard, the token rotated once, the refresh lock cleared, and `/auth/me` returned 200 |
| Impersonation | Shared marker; a tab without the session flag clears the session instead of acting as the learner |
| Scope | Frontend only |

## 5.65.23 deployment verification

Production and development. A frontend navigation patch: a shorter default
sidebar with a persisted More toggle, and a role-aware Ctrl+K command palette.

| Check | Result |
|---|---|
| `/api/version` | `5.65.23` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.23`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.23`, `ocr-frontend:pre-v5.65.23` on production |
| Navigation e2e (dev) | Tools hidden by default; More reveals them; Ctrl+K opens; a student search for "system" shows no admin entries; "profile" returns Profile and Security and MFA; Escape closes |
| Scope | Frontend only; no backend or lab image changes |

## 5.65.22 deployment verification

Production and development. A frontend-only RangeBox patch: a connecting
overlay for Kasm, a Reload page action, reconnect on tab return, a remembered
mobile bypass, and a safer lab dock.

| Check | Result |
|---|---|
| `/api/version` | `5.65.22` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.22`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.22`, `ocr-frontend:pre-v5.65.22` on production |
| Scope | Frontend only; no backend or lab image changes |

## 5.65.21 deployment verification

Production and development. A learner-experience patch: the student dashboard's
learning analytics, surveys, and completion matrix are collapsed, and the
sidebar's accessible name matches its visible text.

| Check | Result |
|---|---|
| `/api/version` | `5.65.21` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` (no migration in this release) |
| Signed tag | `v5.65.21`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.21`, `ocr-frontend:pre-v5.65.21` on production |
| Accessibility | First axe pass at 375/768/1280 on dashboard, discover, profile, and RangeBox: zero violations at the two smaller widths; the single serious 1280 finding was the sidebar label, fixed in this release |
| Dashboard height | 2,834 px at 1280 and 4,544 px at 375 after the collapse, down from a roughly 10k-pixel desktop scroll |

## 5.65.20 deployment verification

Production and development. A security and UI patch: mandatory MFA enrollment
for local `admin`/`instructor` password sessions, opt-in passkeys, accessible
focus and keyboard controls, a queued toast channel, and a distinct RangeBox
session-ended state.

| Check | Result |
|---|---|
| `/api/version` | `5.65.20` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0081_webauthn` on both hosts |
| Migration | Adds `webauthn_credentials` and `webauthn_challenges`. Production ran the guarded revision cleanly from `0080`; development had been stamped after the unguarded first attempt in 5.65.19 |
| Signed tag | `v5.65.20`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.20`, `ocr-frontend:pre-v5.65.20` on production |
| Passkey end-to-end | Development: virtual-authenticator registration, session clear, and passkey sign-in all passed against `/api/auth/webauthn/*` |
| MFA policy | Active for local password sessions. SSO and first-run setup sessions are exempt |
| Wiki | 14 sites rebuilt on both hosts |

**5.65.19 was development-only.** It shipped the MFA policy and passkeys but
was not promoted: its migration was not idempotent against startup
`create_all`, and passkey authentication serialised stored transport hints
incorrectly. Both defects are fixed in 5.65.20.

## 5.65.18 deployment verification

Production and development. An operations patch: the monitor takes an explicit
offsite ssh identity, and the root-run monitor script and its units join the
supply-chain lock.

| Check | Result |
|---|---|
| `/api/version` | `5.65.18` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.18`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.18`, `ocr-frontend:pre-v5.65.18` on production |
| Supply-chain lock | 911 files and 223 lab hashes; now includes `scripts/monitor-deployment.sh`, `ocr-monitor.service`, and `ocr-monitor.timer` |
| Monitor identity | Code and documentation shipped. Setting `OFFSITE_SSH_IDENTITY` in `/etc/opencyberrange/monitor.env` needs one root edit on production; until then the check still uses the existing root ssh config |
| Development monitor | `ocr-monitor.timer` is still not installed on development |

## 5.65.17 deployment verification

Production and development. A naming patch: the career-navigation feature is
**Career GPS** in every user-visible string, document, workbook page, and manual
page. No API, data, evidence, or schema change.

| Check | Result |
|---|---|
| `/api/version` | `5.65.17` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.17`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.17`, `ocr-frontend:pre-v5.65.17` on production |
| Stored identifier | Unchanged: `cyber_gps`, so consent states, revocations, and audit rows keep resolving |
| Wiki | 14 sites rebuilt on both hosts, publishing the renamed pages |

## 5.65.16 deployment verification

Production and development. A feature patch: the Career GPS navigation contract
(position, routes, and pivot analysis over competency evidence) and the Release 6
chart scope that will render it.

| Check | Result |
|---|---|
| `/api/version` | `5.65.16` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.16`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.16`, `ocr-frontend:pre-v5.65.16` on production |
| Frontend image | Rebuilt, because the version changed |
| Boot units | Installed and enabled on both hosts; `ocr-monitor.timer` runs on production only |
| Wiki | Rebuilt, publishing the learning-resource pages and Further Reading sections added since 5.65.15 |

## 5.65.15 deployment verification

Production and development. A maintenance patch: dependency majors, memory
ceilings for the legacy development layout, and the external learning-resource
register.

| Check | Result |
|---|---|
| `/api/version` | `5.65.15` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.15`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Advisories | `npm audit` reports 0 |
| Rollback | `opencyberrange-backend:pre-v5.65.15`, `ocr-frontend:pre-v5.65.15` on production |
| Memory ceilings | Applied on development's legacy layout as well: database 8 GiB, backend 2 GiB, frontend 256 MiB, Valkey 512 MiB |
| Wiki | Rebuilt, publishing the Further Reading pages added by the resource register |

## 5.65.14 deployment verification

Production and development. A maintenance patch: five dependency advisories
cleared, an in-range currency pass on both dependency trees, and the restore
drill fixed for append-only tables.

| Check | Result |
|---|---|
| `/api/version` | `5.65.14` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.14`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Scorecard, and Security delta review passed on the tagged commit |
| Advisories | `npm audit` reports 0; the five open alerts (cross-spawn, minimatch) are cleared |
| Rollback | `opencyberrange-backend:pre-v5.65.14`, `ocr-frontend:pre-v5.65.14` on production. Development has no rollback tag because its legacy `deploy-updates.sh` path does not create one; it rolls back by rebuilding the previous tag |
| Frontend image | Rebuilt, because the dependency tree changed |
| Boot units | Installed on both hosts (carried from 5.65.13). Production's `ocr-monitor.timer` runs as the deploy user; the database-integrity timer had not yet completed its first run at the time of this statement |

## 5.65.13 deployment verification

Production and development. A hardening patch: upload sanitisation and limits,
SAML/LDAP email linking opt-in, a link-local guard on outbound identity-provider
requests, a repaired deploy safety net, container memory ceilings, and tenant
derivation for support tickets.

| Check | Result |
|---|---|
| `/api/version` | `5.65.13` on production and development |
| `/health` | `healthy`, database up |
| Alembic | `0080_beginning_level_names` (no migration in this release) |
| Signed tag | `v5.65.13`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.13`, `ocr-frontend:pre-v5.65.13` on production and development |
| Memory ceilings | Applied on production: database 8 GiB, backend 2 GiB, frontend 256 MiB, Valkey 512 MiB. Development still runs the legacy root Compose file, which this release does not modify, so its containers remain unbounded |
| Tenant RLS | `journey_tickets` now reports `relrowsecurity = true` with four policies and the derivation trigger on production |
| Boot units | Still not installed (carried from 5.65.10); one `sudo` run per host. `ocr-platform.service` remains `inactive (dead)` on production from the 6 December boot failure |
| Wiki | 14 sites rebuilt on both hosts |

## 5.65.12 deployment verification

Production and development. A security and content patch: lab compose
allowlist, SSO link hardening, lab egress cleanup, RangeBox VNC restriction,
and the Web lab content pass.

| Check | Result |
|---|---|
| `/api/version` | `5.65.12` on production and development |
| `/health` | `healthy`, database up |
| Signed tag | `v5.65.12`, verified against the release key |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Rollback | `opencyberrange-backend:pre-v5.65.12`, `ocr-frontend:pre-v5.65.12` on production; development rolls back by rebuilding `v5.65.11` |
| RangeBox image | Rebuilt on production and development on 6 December. `6080` allows only loopback and `10.200.0.0/16`; the smoke container starts healthy and returns 200. Production rollback image: `opencyberrange/rangebox:pre-5.65.12` |
| Host firewall | The removed lab-to-lab ACCEPTs take effect on the next platform start or an explicit `harden-lab-egress.sh` run |
| Boot units | Still not installed (carried from 5.65.10); one `sudo` run per host |

## 5.65.11 deployment verification

Production and development. A one-line identity guard: a container without an
explicit host name no longer reports its 12-character container ID as the
instance node. Production already showed `ocr`; development now shows `dev`
from `OCR_INSTANCE_NODE`.

| Check | Result |
|---|---|
| `/api/version` | `5.65.11` on production and development |
| `/health` | `healthy`, database up |
| Instance identity | Production `ocr`, development `dev`; both `mode: primary` |
| Rollback | `opencyberrange-backend:pre-v5.65.11`, `ocr-frontend:pre-v5.65.11` |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Boot units | **Not yet installed**; `deploy/systemd/install-platform-units.sh` needs one `sudo` run on each host |

## 5.65.10 deployment verification

Production and development. A boot-recovery and instance-identity release. See
[Release 5.65.10 deliverables](archive/release-deliverables/RELEASE-5.65.10-DELIVERABLES.md).

| Check | Result |
|---|---|
| `/api/version` | `5.65.10` on production and development |
| `/health` | `healthy`, database up |
| PostgreSQL | **17.12** |
| Alembic | **`0080_beginning_level_names`** |
| Data | 73 users, 223 labs, 146 completions, 1,731 activity events |
| Instance identity | Production reports host `ocr`; the admin card and failover banner are live |
| Rollback | `opencyberrange-backend:pre-v5.65.10`, `ocr-frontend:pre-v5.65.10` |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review passed on the tagged commit |
| Boot units | **Not yet installed**; `deploy/systemd/install-platform-units.sh` needs one `sudo` run on each host |

The release also records two HA findings: the PostgreSQL standby has no
replication role or `pg_hba` entry, and the Valkey Sentinel was stopped after it
promoted production and left both hosts as masters.

## 5.65.8 deployment verification

Production only. This release carries the wiki sanitizer that `v5.65.7` could
not deploy, the RangeBox Firefox profile seed, and the deploy-guard fix.

| Check | Result |
|---|---|
| `/api/version` | `5.65.8` |
| `/health` | `healthy`, database up |
| PostgreSQL | **17.12** |
| Alembic | **`0080_beginning_level_names`** |
| Data | 146 completions, 73 users, 223 labs, 1,729 activity events, 4 learner journeys |
| Wiki build | `sanitized 389 Markdown source file(s)` — the workbook sanitizer is live |
| RangeBox | `opencyberrange/rangebox:lite` 7.39 GB and `:full` 9.97 GB rebuilt; seeded Firefox profile and sandbox stylesheet present |
| Deploy guard | Passed with no running lab containers; six stale error-session networks had previously blocked `v5.65.7` |
| Rollback | `opencyberrange-backend:pre-v5.65.8`, `ocr-frontend:pre-v5.65.8`, plus the release backup |
| CI | CI, Quality checks, CodeQL, Trivy, image scan, Scorecard, and Security delta review passed on the tagged commit |

`v5.65.7` was tagged and signed but never deployed: its deploy was refused by the
old guard. Its content ships here.

## 5.65.6 deployment verification

Production only. The frontend audit fixes, the RangeBox `clear` wrapper and
one-time banner, and the refreshed threat snapshot.

| Check | Result |
|---|---|
| `/api/version` | `5.65.6` on production |
| `/health` | `healthy`, database up |
| PostgreSQL | **17.12** |
| Alembic | **`0080_beginning_level_names`** |
| Data | 146 completions, 73 users, 223 labs, 1,720 activity events, 4 learner journeys |
| Threat snapshot | `generated_at 2026-12-05T22:13:30Z`, 151 countries, 517,795 observations |
| Rollback | `opencyberrange-backend:pre-v5.65.6`, `ocr-frontend:pre-v5.65.6`, plus `pre-pg17-final.dump` |
| Superseded by | `v5.65.8` |

The PostgreSQL 17.12 move was completed after a full restore from
`pre-pg17-final.dump`; the restore-as-owner procedure is in
[DATABASE-MIGRATIONS.md](DATABASE-MIGRATIONS.md).

## 5.65.4 deployment verification

Production only. This release also moved the database from PostgreSQL 15.19 to
17.12.

| Check | Result |
|---|---|
| `/api/version` | `5.65.4` on production; development remains `5.65.3` |
| `/health` | `healthy`, database up |
| PostgreSQL | **17.12** |
| Alembic | **`0080_beginning_level_names`** |
| Restored data | 145 completions, 1,720 activity events, 113 lab sessions, 223 labs, 98 platform settings, 4 learner journeys, 73 users |
| Labs | **223** |
| Tenant isolation | `PASSED`, 47 tenant tables, 0 leaked |
| Rollback | `opencyberrange-backend:pre-v5.65.4`, `ocr-frontend:pre-v5.65.4`, plus the dump |

### Restore incident and recovery

The first restore ran as `ocr_migrator` into a database whose schema the backend
had already migrated. That role cannot create objects in a fresh `public` schema
or own the `pgcrypto` extension, so many `COPY` steps failed while the operation
reported success. Learners lost completions, journey selections, and profile
settings even though `/health` was green.

Recovery, completed the same day:

1. Stop the backend and frontend.
2. Drop and recreate `labdb` owned by `labuser`.
3. `pg_restore --no-owner` as `labuser` — exit 0, no errors.
4. `bootstrap-db-roles.sh` to move object ownership to `ocr_migrator` and
   re-grant runtime access.
5. Start the app and compare row counts with the dump.

Counts now match the dump: 145 completions, 1,720 activity events, 113 sessions,
4 journeys, 98 platform settings. The dump was never at fault.

Rules this adds:

- **Restore as the object owner, then re-apply role separation.** Restoring as
  the migrator into a migrated schema silently drops data.
- **A restore that prints errors is a failed restore.** `pg_restore` exits 0
  with `errors ignored`; the operator must check the error count and row counts.
- **`/health` does not prove data is present.** Verify catalogue and activity
  counts after any restore.

The `ocr_migrator` role also had to be recreated on the new cluster
(`bootstrap-db-roles.sh`) before the backend could start.

## 5.65.3 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.65.3` on development and production |
| `/health` | `healthy`, database up on both hosts |
| Alembic | **`0080_beginning_level_names`** (no migration ran) |
| Wikis | 14 sites rebuilt |
| Dimensions and ledger | `PASS`; chain breaks 0 |
| Rollback | `opencyberrange-backend:pre-v5.65.3`, `ocr-frontend:pre-v5.65.3` on production |
| CI | CI, Quality, CodeQL, Trivy, Image scan, Scorecard, and Security delta review passed on `02b98036` |
| Deployment | 5 December 2026; development `deploy-updates.sh`, production `deploy-inplace.sh` |

`v5.65.2` was tagged and signed but never deployed; its content is included here.

## 5.65.0 deployment verification

Backfilled on 5 December 2026 from the live host and the release record; it was
deployed on 3 December 2026 and had no verification section at the time.

| Check | Result |
|---|---|
| `/api/version` | `5.65.0` on production |
| `/health` | `healthy`, database up |
| Alembic | **`0080_beginning_level_names` (head)** |
| Rollback | `opencyberrange-backend:pre-v5.65.0`, `ocr-frontend:pre-v5.65.0` present on the host |
| CI | CI, Quality, CodeQL, Trivy, Image scan, Scorecard, and Security delta review passed on `v5.65.0` |
| Migration | none |

Route and asset spot checks were not recorded at deploy time and are not
reconstructed here. The signed tag and this row set are the record.

## 5.65.1 deployment verification

A documentation-only patch, deployed to development and production on
5 December 2026.

| Check | Result |
|---|---|
| `/api/version` | `5.65.1` on development and production |
| `/health` | `healthy`, database up on both hosts |
| Alembic | **`0080_beginning_level_names`** (no migration ran) |
| Checkout on host | tag `v5.65.1` |
| Wikis | 14 sites rebuilt on both hosts |
| Dimensions and ledger | `PASS`; chain breaks 0 |
| Warnings | 21 labs missing chapter/workbook and 9 missing skills/MITRE on development only — the nine test rows, not a production gap |
| Lab tool metadata | 0 labs updated; manifest current |
| Service unit | not written on development (no root); the running platform is unaffected |
| Rollback | `opencyberrange-backend:pre-v5.65.1`, `ocr-frontend:pre-v5.65.1` on production; rebuild `v5.65.0` on development |
| CI | CI, Quality, CodeQL, Trivy, Image scan, Scorecard, and Security delta review passed on `v5.65.1` |
| Deployment | production `deploy-inplace.sh`; development `deploy-updates.sh`, backup `.backups/20261205_195201` |

## 5.64.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.64.1` on production and development |
| Alembic | **`0080_beginning_level_names` (head)** |
| Routes | `/`, `/login`, `/discover`, `/exercises/web`, and `/dashboard` return `200` |
| Learner hero | deployed `StudentDashboard-BSEaC2P8.js` contains `hero__objective` and both first-run labels |
| Assets | production serves `index-DBM0ra3r.js` and the matching `StudentDashboard` chunk |
| Rollback | `opencyberrange-backend:pre-v5.64.1`, `ocr-frontend:pre-v5.64.1` on production |
| CI | CI, Quality, CodeQL, and Image scan all passed on `v5.64.1` |

No migration ran. Both hosts rebuilt the 14 wiki sites and found no changed lab
images. `v5.64.0` was deployed for a short window and superseded the same day:
it passed the runtime checks but failed the onboarding phrase gate and the i18n
string budget, which `v5.64.1` fixes. The `v5.64.0` tag remains signed and is not
moved.

## 5.63.14 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.14` on production and development |
| Alembic | **`0080_beginning_level_names` (head)** |
| Stale-tab recovery | `ocr_stale_chunk_reload` and `vite:preloadError` present in `index-CimQBvyA.js` on both hosts |
| Assets | all 20 files referenced by `index.html` return `200` on production |
| Routes | `/login`, `/discover`, `/exercises/web`, and `/dashboard` return `200` |
| Watch | `OK version=5.63.14 health=healthy assets=20/20 routes=4/4 disk_free_gb=45` |
| Rollback | `opencyberrange-backend:pre-v5.63.14`, `ocr-frontend:pre-v5.63.14` on production |

No migration ran. The production wiki rebuilt all 14 sites, and the lab-image
refresh found no changed labs. Tabs still holding the `5.63.13` bundle must
refresh once; from `5.63.14` onward a deploy recovers an open tab itself.

## 5.63.13 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.13` on production and development |
| Alembic | **`0080_beginning_level_names` (head)** |
| Levels | RangeBox Foundations, Command Line Files and Networks, Defensive Evidence, Applied Challenges |
| Session flags | `network-0-2-dns-basics` harness: TXT record contains the flag; 1/1 pass |
| Issue form | Quick No flag found / Flag rejected / Target unreachable / Workbook problem options deployed |
| Watch | `OK version=5.63.13 idle_tx=0 5xx_5m=0 disk_free_gb=46 track=200 workbook=302` |
| Rollback | `opencyberrange-backend:pre-v5.63.13`, `ocr-frontend:pre-v5.63.13` on production |

The learner session with the empty TXT record was stopped cleanly before the
deploy. The next launch of that lab receives the corrected session flag.

## 5.63.12 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.12` on production and development |
| Alembic | **`0079_beginning_cybersecurity` (head)** |
| Track | `beginning-cybersecurity`, "Beginning Cybersecurity"; 18 labs; 0 `high-school` labs |
| Levels | 1-4 (renumbered from 9-12 by migration `0079`) |
| Workbook | `wiki/range/beginning-cybersecurity/CH_BC01_RangeBox_Foundations/...` present; old `high-school` wiki directory gone |
| Lab images | 18/18 rebuilt; 48 GB free after prune |
| Health | `/api/version` 200; track route 200; workbook 302 to sign-in without a session |
| Watch | `OK version=5.63.12 idle_tx=0 5xx_5m=0 disk_free_gb=48` |
| Rollback | `opencyberrange-backend:pre-v5.63.12`, `ocr-frontend:pre-v5.63.12` on production |

The level display names still read "Beginner Stage 1-4" in the database; the
chapter display names are the age-neutral titles. Renaming those rows is the
next small patch.

## 5.63.11 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.11` on production and development |
| Alembic | **`0078_journey_tickets` (head)**; no new migration |
| Health | `/api/version` 200 through nginx; backend container healthy |
| Endpoints | `/api/support/requests` returns 401 unauthenticated |
| Tool sync | `python -m app.scripts.sync_lab_tools` reports `updated 0 lab(s)` |
| Wiki | 14 sites rebuilt; the beginning-pathway workbook returns 200 to an enrolled learner |
| Supply chain | Signed tag `v5.63.11` verified; lock 212 files / 223 labs |
| Watch | `OK version=5.63.11 idle_tx=0 5xx_5m=0 disk_free_gb=46` |
| Rollback | `opencyberrange-backend:pre-v5.63.11`, `ocr-frontend:pre-v5.63.11` on production |

Practice-evidence spot check on the pilot learner `kokofan`: formula `2026.15`,
investigative evidence 0, career alignment `linux` (3 completed labs), Atlas
recommendation `defensive`; the OSINT and AppSec families are locked with 0
domain evidence.

## 5.63.10 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.10` on production and development |
| Alembic | **`0078_journey_tickets` (head)**; migrations `0076`–`0078` applied |
| New tables | `lab_issues` (`0076`), `question_reviews` (`0077`), `journey_tickets` (`0078`) |
| Health | Backend `/health` 200; backend and frontend containers `healthy` |
| Endpoints | `/api/support/requests` and `/api/admin/support/requests` return 401 unauthenticated |
| Tool sync | `python -m app.scripts.sync_lab_tools` reports `updated 0 lab(s)` (idempotent) |
| Workbook | Served same-origin under `/wiki/`; iframe renders styled and pasted commands are not blocked |
| Supply chain | Signed tag `v5.63.10` verified; lock 212 files / 223 labs |
| Watch | `OK version=5.63.10 idle_tx=0 5xx_5m=0 disk_free_gb=46` |
| Rollback | `opencyberrange-backend:pre-v5.63.10`, `ocr-frontend:pre-v5.63.10` on production |

The deploy produced one `/api/version` 502 and two `/wiki/` 500s while the
containers restarted; no backend application errors, and they aged out of the
watch window.

## 5.63.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.63.0` on production and development |
| Alembic | **`0075_cleanroom_sessions` (head)**; migrations `0073`–`0075` applied |
| New tables | `campaign_instances`, `campaign_artifacts`, `campaign_state`, `campaign_events`, `campaign_questions`, `campaign_tickets`, `capacity_ledger`, `cleanroom_sessions` |
| Health | Backend `/health` 200 on both hosts; frontend containers healthy |
| Endpoints | `/api/campaigns`, `/api/research/requests/{id}/cleanroom`, and `/api/evidence/export` return 401 unauthenticated |
| Workbook | `wiki_origin` is the proxied 443 origin on both hosts; `/wiki/` returns 302 to sign-in; no `:8443` origin advertised |
| Supply chain | Signed tag `v5.63.0` verified; lock 195 files / 223 labs |
| Backups | Dev and prod pre-release dumps taken and gzip-tested |
| Rollback | `opencyberrange-backend:pre-v5.63.0`, `ocr-frontend:pre-v5.63.0` on production |

## 5.62.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.62.0` on production and development |
| Alembic | **`0072_research_requests` (head)**; migrations `0071` and `0072` applied |
| New tables | `course_data_contracts`, `learner_consents`, `research_requests`, `research_approvals` present on both hosts |
| Health | Production and development backend/frontend containers `healthy` |
| Endpoints | `/api/courses/{id}/data-contract` and `/consent` return 401 unauthenticated |
| Change scope | Evidence provenance, per-course contract and consent, artifact retention, research approvals, and the 7.1 journey contract |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261129-122230.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261129_121544` |
| Rollback images | `opencyberrange-backend:pre-v5.62.0`, `ocr-frontend:pre-v5.62.0` on production |

Three labs changed content with the journey block and need one re-attestation
each: `linux-1-1-ssh-service-detection`, `linux-1-5-nse-script-enumeration`,
`linux-2-1-ssh-basic-login`.

## 5.61.5 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.61.5` on production and development |
| Alembic | **`0070_lab_submissions` (head)**; the 6.5 migration is not in this release |
| Health | Production and development backend/frontend containers `healthy` |
| Change scope | Exam mode, ATT&CK validation, notebook guidance and links, submit-save fix, unclickable email addresses, the SWOCTS wallpaper, and the re-attested contract manifest |
| Contract coverage | **223 of 223 reviewed** |
| NICE mapping | **223 of 223** reviewed |
| Wallpaper | Branded `opencyberrange/rangebox:lite` built on both hosts |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261129-065705.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261129_064654` |
| Rollback images | `opencyberrange-backend:pre-v5.61.5`, `ocr-frontend:pre-v5.61.5` on production |

## 5.61.3 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.61.3` on production and development |
| Alembic | **`0070_lab_submissions` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Change scope | Kasm clipboard bridge (5.61.2) and the EICAR flag/hint fix (5.61.3) |
| EICAR render plan | **None**; the lab tree no longer declares `flag_path`, so the archive flag and the grader agree |
| Registered labs | Production **223**, development **232** |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261129-052347.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261129_051741` |
| Rollback images | `opencyberrange-backend:pre-v5.61.3`, `ocr-frontend:pre-v5.61.3` on production |

## 5.61.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.61.1` on production and development |
| Alembic | **`0070_lab_submissions` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Change scope | Lab-launch flag fix, 223 imported contract reviews (RLS and hash export fixes), topology contract gate, hint/ATT&CK corrections |
| Contract coverage | **223 of 223 reviewed (100%)** on both hosts |
| NICE mapping | Production **223 of 223** labs; 222 reviewed and the status-code lab provisional |
| Registered labs | Production **223**, development **232** |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261129-043352.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261129_042733` |
| Rollback images | `opencyberrange-backend:pre-v5.61.1`, `ocr-frontend:pre-v5.61.1` on production; development rolls back by rebuilding `v5.61.0` |

Development skipped the systemd unit without root, as expected on a sudo-less
deploy. Both hosts wrote the verified ref and SHA to the state file.

## 5.61.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.61.0` on production and development |
| Alembic | **`0070_lab_submissions` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Change scope | Evidence notebook and instructor grading (API + UI), the status-code trust lab, the lab-count gate, and host-script/backup/TLS/monitoring hardening |
| Registered labs | Production **223** (after discovery), development 232 (keeps extra test rows) |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261128-225217.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261128_224604` |
| Rollback images | `opencyberrange-backend:pre-v5.61.0`, `ocr-frontend:pre-v5.61.0` on production; development rolls back by rebuilding `v5.60.0` |

The development deploy ran twice: the first run was executing the 5.60.0
script, so it still aborted at the systemd write. The second run used the
5.61.0 script, skipped the unit with a warning, and wrote `.update-state` with
`verified_ref` and `verified_sha`. That is the bootstrapping behaviour expected
from a host-script fix: it applies on the next deploy.

Production registered 222 labs after the deploy and 223 after
`discover_labs.py`, confirming the new lab is seeded.

## 5.60.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.60.0` on production and development |
| Alembic | **`0069_redact_tester_flags` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Change scope | Security release: tester flag redaction and timeout coercion (RB-03/RB-04), analytics minor exclusion (RB-05), admin threadpool correction (RB-01), host-script trust and secret-hygiene hardening, and the privacy audit gate |
| Registered labs | Production 218, development 231 |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261128-054108.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261128_053346` |
| Rollback images | `opencyberrange-backend:pre-v5.60.0`, `ocr-frontend:pre-v5.60.0` on production; development rolls back by rebuilding `v5.59.0` |

The development deploy completed the build, verification, and wiki stages and
reported `5.60.0` healthy. The final `ocr-platform.service` write was skipped
because the deploy user has no passwordless sudo; the unit file did not change
in this release and the running platform was unaffected. The development
`.update-state` file still shows the 5.59.0 timestamp for the same reason.

5.60.0 closes the four critical tester/analytics blockers found in the security
review, moves blocking admin handlers into the threadpool, hardens the host
updater and installers, and adds an automated privacy audit gate.

Post-deploy artifact check: both checkouts are at tag `v5.60.0`; the deployed
backend image contains `_redact_flags` and `require_tenant` in
`app/routers/exercise_tester.py`, and
`scripts/audit-privacy-exclusions.py --summary` reports **0 findings** on both
hosts. This confirms the reviewed files, not only the version string, are the
ones running.

## 5.59.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.59.0` on production and development |
| Alembic | **`0068_mfa_replay_guard` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Change scope | Capstone Builder editor and Markdown/PDF exports; per-session flags for 149 of 222 labs; runtime flag verifier; flag-exposure Quality gate |
| Registered labs | Production 218, development 231 |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261127-220737.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261127_220417` |
| Rollback images | `opencyberrange-backend:pre-v5.59.0`, `ocr-frontend:pre-v5.59.0` on production; development rolls back by rebuilding `v5.58.1` |

5.59.0 adds the Capstone Builder editor and plan exports, extends per-session
flags to 149 labs with a replace mode, adds the runtime flag verifier, and makes
the flag-exposure audit a Quality gate.

## 5.58.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.58.1` on production and development |
| Alembic | **`0068_mfa_replay_guard` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Change scope | Documentation-only patch; runtime behaviour unchanged |
| Registered labs | Production 218, development 231 |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261127-134416.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261127_134100` |
| Rollback images | `opencyberrange-backend:pre-v5.58.1`, `ocr-frontend:pre-v5.58.1` on production; development rolls back by rebuilding `v5.58.0` |

5.58.1 rebuilds the root README as a landing page, aligns current claims,
labels older records historical, adds a browse-by-intent documentation index,
and repairs double-encoded punctuation.

## 5.58.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.58.0` on production and development |
| Alembic | **`0068_mfa_replay_guard` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Per-session flags | 112 of 222 labs rotate; 110 baked/static labs remain |
| Lab base images | 225 upstream references pinned by digest in 218 Dockerfiles; image-pin checker clean |
| Instructor reporting | Lab friction CSV and Canvas, Brightspace, Moodle, and generic gradebook exports |
| Registered labs | Production 218, development 231 |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261127-074324.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261127_073926`; `~/backups/ocr-backup-20261127-073603.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.58.0`, `ocr-frontend:pre-v5.58.0` on production; development rolls back by rebuilding `v5.57.0` |

5.58.0 ships per-session flags for baked labs, `LAB_FLAG` for the remaining
runtime labs, digest-pinned lab base images, and the lab friction and LMS
gradebook reports.

## 5.57.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.57.0` on production and development |
| Alembic | **`0068_mfa_replay_guard` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Shared metadata | All 222 labs carry the five review fields |
| Per-session flags | 70 environment-driven labs rotate; baked-flag labs remain on the shared hash |
| Lab lint | 0 errors, 1 warning (unpinned `nginx:alpine`) |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261127-061433.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261127_021501` |
| Rollback images | `opencyberrange-backend:pre-v5.57.0`, `ocr-frontend:pre-v5.57.0` |

5.57.0 ships the shared lab metadata, lab lint gate, workbook normalization,
instructor friction report, copyable workspace context, and per-session flags
for environment-driven labs.

## 5.56.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.56.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Assessment metadata | The release ships the regenerated lab-outcome, competency-review, and NICE v2.2.0 mapping files |
| New lab | `osint-1-4-researcher-self-audit` remains public and active in the 218-lab catalogue |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-225908.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_230227` |
| Rollback images | `opencyberrange-backend:pre-v5.56.1`, `ocr-frontend:pre-v5.56.1` on production; development rolls back by rebuilding `v5.56.0` |

5.56.1 is a generated-metadata and test follow-up to 5.56.0. Alembic stays at
`0067_course_content_rls`; no lab target changed.

## 5.56.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.56.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| New lab registration | `osint-1-4-researcher-self-audit` is `public`, active, at level 38, sort order 4 on both hosts |
| Active lab table | **218** active labs on production and development after discovery |
| Docker smoke test | The lab image builds on development; the container serves the overview with `200` and exposes the review-ticket flag |
| Production wiki | **14** sites rebuilt; the new workbook page is included |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-224208.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_224522` |
| Rollback images | `opencyberrange-backend:pre-v5.56.0`, `ocr-frontend:pre-v5.56.0` on production; development rolls back by rebuilding `v5.55.2` |

5.56.0 adds the researcher self-audit lab and its workbook page. Alembic stays
at `0067_course_content_rls`; discovery registered the new exercise on both
hosts.

## 5.55.2 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.55.2` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Penetration Tester paths | `web`, `linux`, `windows`, `network` |
| Active labs on those paths (development) | Web 27, Linux 37, Windows 64, Network 23 |
| Role API | `/api/profile/roles` returns the canonical track slugs, so the focused catalogue and dashboard match the database |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-221857.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_222218` |
| Rollback images | `opencyberrange-backend:pre-v5.55.2`, `ocr-frontend:pre-v5.55.2` on production; development rolls back by rebuilding `v5.55.1` |

5.55.2 is a pathway-mapping fix. The lab definitions and Alembic schema are
unchanged.

## 5.55.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.55.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Focused route | `GET /exercises?view=focused&target=…` returns the SPA shell with `200` on production; `?view=all` returns `200` on development |
| Backend filter | `GET /api/exercises/tracks?role=…` applies the role filter after the existing visibility and course-assignment checks |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-220040.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_220358` |
| Rollback images | `opencyberrange-backend:pre-v5.55.1`, `ocr-frontend:pre-v5.55.1` on production; development rolls back by rebuilding `v5.55.0` |

5.55.1 is a frontend routing and query-filter patch. The lab definitions and
Alembic schema are unchanged.

## 5.55.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.55.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Role catalogue | Each pathway response includes its `tracks` mapping |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-214404.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_214845` |
| Rollback images | `opencyberrange-backend:pre-v5.55.0`, `ocr-frontend:pre-v5.55.0` on production; development rolls back by rebuilding `v5.54.2` |

5.55.0 adds the career-focused exercise catalogue and dashboard track focus.

## 5.54.2 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.54.2` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Production wiki | **14** sites rebuilt |
| Development wiki | **14** sites rebuilt by the shared one-shot `wiki-builder`; `course`, `range`, `reference`, and `index.html` are present in the frontend `wiki_data` mount |
| Split-layout builder | Development now uses `docker-compose.wiki-builder.yml` for the legacy root compose; the builder reads the checkout directly and does not need a root `mkdocs.yml` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-212227.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_212554` |
| Rollback images | `opencyberrange-backend:pre-v5.54.2`, `ocr-frontend:pre-v5.54.2` on production; development rolls back by rebuilding `v5.54.1` |

5.54.2 is a deployment-tooling patch. The lab definitions and Alembic schema
are unchanged.

## 5.54.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.54.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Briefing route | `GET /exercises/<track>/briefing?labId=…` returns the SPA shell with `200` on both hosts |
| Workbook link | The pop-out computes the link from the shared wiki-origin ref; the regression test sets the origin after mount and asserts the link changes |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-205920.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_210238` |
| Rollback images | `opencyberrange-backend:pre-v5.54.1`, `ocr-frontend:pre-v5.54.1` on production; development rolls back by rebuilding `v5.54.0` |
| Development | Signed tag `v5.54.1` synced into the split layout; backend/frontend rebuilt and verified. The split script's workbook seed step still looks for a root `mkdocs.yml`, which this repository does not track, so the dev wiki volume was not rebuilt. |

5.54.1 is a frontend patch. The lab definitions and Alembic schema are
unchanged.

## 5.54.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.54.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Briefing route | `GET /exercises/<track>/briefing?labId=…` returns the SPA shell with `200` on both hosts; the `ExerciseBriefing` JS/CSS chunks are present in both frontend images |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-204122.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_204525` |
| Rollback images | `opencyberrange-backend:pre-v5.54.0`, `ocr-frontend:pre-v5.54.0` on production; development rolls back by rebuilding `v5.53.1` |
| Development | Signed tag `v5.54.0` synced into the split layout; backend/frontend rebuilt and verified. The split script's workbook seed step still looks for a root `mkdocs.yml`, which this repository does not track, so the dev wiki volume was not rebuilt. |

5.54.0 is a frontend feature release. The lab definitions and Alembic schema are
unchanged.

## 5.53.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.53.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| HA mount | `/var/lib/ocr-ha` is present read-only in the backend on both hosts; the card stays hidden until the collector writes the snapshot |
| Production wiki | **14** sites rebuilt |
| Threat snapshots | Both hosts: `519,839` entries / `152` countries / `13` categories, generated `2026-11-26T17:02:49Z` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-184145.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_184510` |
| Rollback images | `opencyberrange-backend:pre-v5.53.1`, `ocr-frontend:pre-v5.53.1` on production; development rolls back by rebuilding `v5.53.0` |
| Development | Tag `v5.53.1` synced into the split layout; the root compose was updated with the same mount |

5.53.1 mounts the host-collected HA snapshot read-only in the platform compose.

## 5.53.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.53.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Production wiki | **14** sites rebuilt |
| HA card | Hidden as designed; `/var/lib/ocr-ha/status.json` is not installed yet |
| Threat snapshots | Both hosts: `519,839` entries / `152` countries / `13` categories, generated `2026-11-26T17:02:49Z` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-182341.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_182033` |
| Rollback images | `opencyberrange-backend:pre-v5.53.0`, `ocr-frontend:pre-v5.53.0` on production; development rolls back by rebuilding `v5.52.10` |
| Development | Tag `v5.53.0` synced into the split layout; backend healthy, `/api/version` `5.53.0` |

5.53.0 adds the read-only HA status endpoint and Admin card. The witness
endpoint and host collector are implemented in the HA repository; the card
remains hidden until they are installed and the collector writes the snapshot.

## 5.52.10 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.10` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Production wiki | **14** sites rebuilt |
| Threat snapshots | Both hosts: `519,839` entries / `152` countries / `13` categories, generated `2026-11-26T17:02:49Z`; RansomLook `325` posts / `15` groups, generated `2026-11-26T17:02:51Z` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-180512.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_180159` |
| Rollback images | `opencyberrange-backend:pre-v5.52.10`, `ocr-frontend:pre-v5.52.10` on production; development rolls back by rebuilding `v5.52.9` |
| Development | Tag `v5.52.10` synced into the split layout; backend healthy, `/api/version` `5.52.10` |

5.52.10 makes the RangeBox proxy lookup fail closed when its network or subnet
is missing, instead of falling back to a base `.2` address that can belong to
another lab.

## 5.52.9 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.9` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; nginx `-t` passes |
| Production wiki | **14** sites rebuilt |
| Threat snapshots | Both hosts: FireHOL + curated feeds `519,839` entries / `152` countries / `13` categories, generated `2026-11-26T17:02:49Z`; RansomLook `325` posts / `15` groups, generated `2026-11-26T17:02:51Z` |
| Split-layout deploy | Development synced `backend/app/data`; `run-state` preserved |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-174818.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_174504` |
| Rollback images | `opencyberrange-backend:pre-v5.52.9`, `ocr-frontend:pre-v5.52.9` on production; development rolls back by rebuilding `v5.52.8` |
| Development | Tag `v5.52.9` synced into the split layout; backend healthy, `/api/version` `5.52.9` |

5.52.9 keeps `run-state` across split-layout deploys and adds the weekly
threat-feed refresh helper and reviewed cadence.

## 5.52.8 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.8` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Production wiki | **14** sites rebuilt |
| Threat snapshots | Both hosts: FireHOL + curated feeds `519,839` entries / `152` countries / `13` categories, generated `2026-11-26T17:02:49Z`; RansomLook `325` posts / `15` groups, generated `2026-11-26T17:02:51Z` |
| Split-layout deploy | Development synced release data under `backend/app/data`; backups and `run-state` preserved |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-170948.dump` |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_170643` |
| Rollback images | `opencyberrange-backend:pre-v5.52.8`, `ocr-frontend:pre-v5.52.8` on production; development rolls back by rebuilding `v5.52.7` |
| Development | Tag `v5.52.8` synced into the split layout; backend healthy, `/api/version` `5.52.8` |

5.52.8 supersedes 5.52.5 and includes the intervening patches: 5.52.6
(proxy reattach on the allocated `/29` and the derived TLS `:8443` workbook
origin), 5.52.7 (first threat-snapshot refresh and cadence update), and 5.52.8
(curated DShield, Blocklist.de, abuse.ch Feodo, OffSeq Mirage, and IPsum feeds,
plus the split-layout release-data sync).

## 5.52.5 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.5` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Production wiki | **14** sites rebuilt |
| Workbook origin | `https://<host>:8443`; framed L1.1 and L1.2 rendered full bodies with **0 console errors** |
| RangeBox allocator | Live check: with `10.200.212.0/29` held, the next network allocated `10.200.212.8/29`; both removed cleanly |
| RangeBox start | `rangebox_<user>_<lab>` healthy, VNC **Connected**, workbook beside the desktop |
| VPN route verifier | **PASS**: 11 clients, 217 active labs |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-052940.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.52.5`, `ocr-frontend:pre-v5.52.5` on production |
| Development | Tag `v5.52.5` synced into the split layout; backend healthy, `/api/version` `5.52.5` |

5.52.5 supersedes 5.52.1 and includes the intervening patches: the workbook
beside the desktop with the lower pane at the RangeBox width, feedback held
until completion, awaited wiki-cookie ordering, warning-text contrast and
heading fixes, the synchronous workbook new-tab, and the RangeBox proxy-network
allocator. Production now serves the workbook from the separate 8443 origin so
MkDocs Material can use `localStorage`.

## 5.52.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy` |
| Production wiki | **14** sites rebuilt |
| VPN route verifier | **PASS**: 11 clients, 217 active labs |
| VPN peers | 11 configs, 11 Peer Manager peers |
| Today's production logs | No 5xx responses and no backend exceptions |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_025029` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-025032.dump` |
| Post-deploy backup (production) | `~/backups/ocr-backup-20261126-025422.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.52.1`, `ocr-frontend:pre-v5.52.1` on production |
| Development note | The optional `ocr-platform.service` copy needs sudo; the existing unit stayed enabled and active. |

This patch fixes the WireGuard route verifier for the current multi-network
`AllowedIPs`, syncs the two missing peers, adds a global visible focus ring, and
gives the administrator and instructor headers the same restrained accent
treatment as the student and profile surfaces.

## 5.52.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.52.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; `/api/version` `200` |
| nginx | `nginx -t` passed on production |
| Lab definitions | **217** registered; **206** workbook-mapped |
| Production wiki | **14** sites rebuilt |
| Frontend assets | Production contains the new **Submit knowledge check** and **Submit quiz for certificate** bundles |
| Pre-deploy backup (development) | `~/opencyberrange/.backups/20261126_022244` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-022642.dump` |
| Post-deploy backup (production) | `~/backups/ocr-backup-20261126-023027.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.52.0`, `ocr-frontend:pre-v5.52.0` on production |
| Development note | The optional `ocr-platform.service` copy needs sudo; the existing unit stayed enabled and active. |

This release unifies the learner quiz experience across practice exams, exercise
knowledge checks, and level quizzes. It preserves the benchmark versus
certificate distinction while standardising navigation, unanswered warnings, and
confirmation.

## 5.51.2 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.51.2` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | Production and development backend/frontend containers `healthy`; `/api/version` `200` |
| nginx | `nginx -t` passed on production |
| Lab definitions | **217** registered; **206** workbook-mapped |
| Production wiki | **14** sites rebuilt |
| Pre-deploy backup (development) | `~/backups/ocr-backup-20261126-014516.dump` |
| Pre-deploy backup (production) | `~/backups/ocr-backup-20261126-014950.dump` |
| Post-deploy backup (production) | `~/backups/ocr-backup-20261126-015407.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.51.2`, `ocr-frontend:pre-v5.51.2` on both hosts |
| Development note | The optional `ocr-platform.service` copy needs sudo; the existing unit stayed enabled and active. |

The release changes learner UI only: practice-exam navigation and final submission,
the searchable analyst-answer library, theme-safe Journey & mission panels, and
matching manual, README, SECURITY, and licensing updates.

## 5.51.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.51.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | `200` |
| Alembic drift | **`0` operations** |
| Lab definitions | **217**; ZAP lab `web-11-11-zap-baseline-triage` registered |
| Tools route | `/toolbox` returns `200`; `/tools/zap-scan/` returns `200` |
| Threat map | `/threat-awareness` returns `200` |
| Pre-deploy backup | `~/backups/ocr-backup-20261125-061815.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261125-062518.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.51.1`, `ocr-frontend:pre-v5.51.1` |
| Restore drill | **PASSED** (69 users, 217 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,577 activity events) |
| Restore-drift gate | **PASSED** at `0` operations |

5.51.0 was a development-only build; 5.51.1 superseded it before production
because `/tools` collided with the static tool directory route.

## 5.50.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.50.1` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | `200` |
| Alembic drift | **`0` operations** |
| Threat snapshot | `snapshot` mode, `469,828` entries, `148` countries |
| Ransomware snapshot | `snapshot` mode, `291` posts in `7` days, `15` groups |
| Existing routes | `/threat-awareness`, `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-221418.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-221744.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.50.1`, `ocr-frontend:pre-v5.50.1` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `0` operations |

## 5.50.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.50.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | `200` |
| Alembic drift | **`0` operations** |
| Tenant audit | **PASSED**: 47 tables, runtime role, `0` leaked rows |
| Ransomware snapshot | `snapshot` mode, `291` posts in `7` days, `15` groups, generated `2026-11-24T21:58:47Z` |
| Contract drafts | `25` draft rows on production; `0` signed |
| Existing routes | `/threat-awareness`, `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-220234.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-220556.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.50.0`, `ocr-frontend:pre-v5.50.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `0` operations |

## 5.49.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.49.0` on production and development |
| Alembic | **`0067_course_content_rls` (head)** |
| Health | `200` |
| Alembic drift | **`0` operations** |
| Course-owned RLS | Forced RLS on all six new tables |
| Tenant values | `0` null values in `course_cohorts` and `report_exports` |
| Existing routes | `/threat-awareness`, `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-205252.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-205618.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.49.0`, `ocr-frontend:pre-v5.49.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `0` operations |

## 5.48.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.48.0` on production and development |
| Alembic | **`0066_tenant_baseline` (head)** |
| Health | `200` |
| Alembic drift | **`0` operations** |
| Runtime manifest | release `5.48.0` |
| Tenant columns | `0` null `institution_id` values in `activity_events` |
| Existing routes | `/threat-awareness`, `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-203634.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-203951.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.48.0`, `ocr-frontend:pre-v5.48.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `0` operations |

## 5.47.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.47.0` on production and development |
| Alembic | **`0065_legacy_kali_columns` (head)** |
| Health | `200` |
| Alembic drift | `38` operations (down from `48`) |
| Runtime manifest | release `5.47.0` |
| Threat-awareness route | `/threat-awareness` returns `200` |
| Ransomware API | `401` without a token; snapshot `sample`, `285` posts, `10` groups |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-201516.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-201850.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.47.0`, `ocr-frontend:pre-v5.47.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `38` operations |

## 5.46.2 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.46.2` on production and development |
| Alembic | **`0065_legacy_kali_columns` (head)** |
| Health | `200` |
| Alembic drift | `48` operations |
| Runtime integrity | `ok: true`, `215 / 215` labs, release `5.46.2` |
| Manifest release | `5.46.2` |
| Threat-awareness API | `401` without a token; `/threat-awareness` returns `200` |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-191033.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-191400.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.46.2`, `ocr-frontend:pre-v5.46.2` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `48` operations |

## 5.46.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.46.1` on production and development |
| Alembic | **`0065_legacy_kali_columns` (head)** |
| Health | `200` |
| Alembic drift | `48` operations |
| Threat-awareness panel | `/threat-awareness` returns `200`; `/api/threat-awareness` returns `401` without a token |
| Snapshot | `sample` mode, `17,980` reported entries across `13` countries |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-190258.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-190626.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.46.1`, `ocr-frontend:pre-v5.46.1` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |
| Restore-drift gate | **PASSED** at `48` operations |

## 5.46.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.46.0` on production |
| Alembic | **`0065_legacy_kali_columns` (head)** |
| Health | `200` |
| Alembic drift | `48` operations |
| Host agent | `ocr-labd` spike installed; mutating routes return `501` |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-185419.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.46.0`, `ocr-frontend:pre-v5.46.0` |
| Follow-up | 5.46.1 aligns the threat-awareness panel with the design tokens |

## 5.45.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.45.0` on production |
| Alembic | **`0065_legacy_kali_columns` (head)** |
| Health | `200` |
| Schema cleanup | Legacy Kali columns: `0`; missing FK indexes: `10` |
| Alembic drift | `48` operations (down from `93`) |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review`, `/journey`, `/impact`, `/practice` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-181940.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-182316.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.45.0`, `ocr-frontend:pre-v5.45.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.44.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.44.0` on production and development |
| Alembic | **`0062_index_dedupe` (head)** |
| Health | `200` |
| Shared login throttle | Valkey/Redis connected; record `1-5`, retry `1`, clear `0` |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review`, `/journey`, `/impact`, `/practice` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-173551.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-173923.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.44.0`, `ocr-frontend:pre-v5.44.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.43.1 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.43.1` on production and development |
| Alembic | **`0062_index_dedupe` (head)** |
| Health | `200` |
| Helper image | `ocr-lab/netprobe:1.0` present; `ip`, `iptables`, `bridge`, `tc`, and `conntrack` verified |
| Dependencies | FastAPI `0.165.0`, SQLAlchemy `2.1.9`, Pydantic `2.14.4`, pydantic-settings `2.16.3` |
| Existing routes | `/contract-review`, `/my-evidence`, `/evidence-review`, `/journey`, `/impact`, `/practice` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-170800.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-171127.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.43.1`, `ocr-frontend:pre-v5.43.1` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.42.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.42.0` on production and development |
| Alembic | **`0062_index_dedupe` (head)**; migrations `0061`-`0062` applied |
| Health | `200` |
| Learner contract status | `/contract-review` returns `200`; `/api/competency-reviews/catalogue` is gated (`401` unauthenticated) |
| Existing routes | `/journey`, `/impact`, `/practice`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| CSP | `frame-src` includes dynamic lab targets; `frame-ancestors 'self'` |
| Database index hygiene | Duplicate exact index sets: `0`; hot indexes present: `2` |
| Cross-worker state | `/app/run-state` exists with mode `750`, owned by `ocr` |
| Host | Kernel `6.8.0-151`, Docker `29.10.0`; no reboot required |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-161705.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-162049.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.42.0`, `ocr-frontend:pre-v5.42.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.41.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.41.0` on production and development |
| Alembic | **`0060_competency_reviews` (head)**; migration `0060` applied |
| Health | `200` |
| Contract review | `/contract-review` returns `200`; `/api/competency-reviews/catalogue` is gated (`401` unauthenticated) |
| Existing routes | `/journey`, `/impact`, `/practice`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-060903.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-061257.dump` |
| Rollback images | `opencyberrange-backend:pre-v5.41.0`, `ocr-frontend:pre-v5.41.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.40.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.40.0` on production and development |
| Alembic | **`0059_capstone_plans` (head)**; migration `0059` applied |
| Health | `200` |
| Capstone API | `/api/capstones/profiles` is gated (`401` unauthenticated) |
| Existing routes | `/journey`, `/impact`, `/practice`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-043101.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-043218.dump` |
| Rollback images | `opencyberrange-backend:pre-5.40.0`, `ocr-frontend:pre-5.40.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## 5.39.0 deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.39.0` on production and development |
| Alembic | **`0058_practice_sessions` (head)**; migrations `0054`-`0058` applied |
| Health | `200` |
| New routes | `/journey`, `/impact`, `/practice`, `/my-evidence`, `/evidence-review` return `200` |
| SSO | Authentik OIDC provider present; `sso_enabled` is true |
| Development smoke | login, journey, contribution, archive, recognition, practice, scoring, and progress passed |
| Pre-deploy backup | `~/backups/ocr-backup-20261124-033307.dump` |
| Post-deploy backup | `~/backups/ocr-backup-20261124-033536.dump` |
| Rollback images | `opencyberrange-backend:pre-5.39.0`, `ocr-frontend:pre-5.39.0` |
| Restore drill | **PASSED** (69 users, 215 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,575 activity events) |

## Release identity

| Item | Value |
|---|---|
| Edition | **Community / Academic** (single-host) |
| Release | **5.57.0** |
| Signed tag | **`v5.57.0`** |
| Runtime code commit | `702d0fcb` (signed tag `v5.57.0`) |
| Previous release | `5.56.4` (signed tag `v5.56.4` at `7c48c691`) |
| Alembic revision | **`0068_mfa_replay_guard`** |
| Development host | `<dev-host-ip>` |
| Production host | `<prod-host-ip>` / `https://<platform-host>` |
| Repository | `RobChaykoski/opencyberrange` (`main`) |
| Pre-5.57.0 backup | `~/backups/ocr-backup-20261127-061433.dump` |
| Pre-5.56.1 backup | `~/backups/ocr-backup-20261126-225908.dump` |
| Pre-5.44.0 backup | `~/backups/ocr-backup-20261124-173551.dump` |
| Post-5.44.0 backup | `~/backups/ocr-backup-20261124-173923.dump` |
| Pre-5.43.1 backup | `~/backups/ocr-backup-20261124-170800.dump` |
| Post-5.43.1 backup | `~/backups/ocr-backup-20261124-171127.dump` |
| Pre-5.42.0 backup | `~/backups/ocr-backup-20261124-161705.dump` |
| Post-5.42.0 backup | `~/backups/ocr-backup-20261124-162049.dump` |
| Pre-5.41.0 backup | `~/backups/ocr-backup-20261124-060903.dump` |
| Post-5.41.0 backup | `~/backups/ocr-backup-20261124-061257.dump` |
| Pre-5.40.0 backup | `~/backups/ocr-backup-20261124-043101.dump` |
| Post-5.40.0 backup | `~/backups/ocr-backup-20261124-043218.dump` |
| Pre-5.39.0 backup | `~/backups/ocr-backup-20261124-033307.dump` |
| Post-5.39.0 backup | `~/backups/ocr-backup-20261124-033536.dump` |
| Pre-5.30.2 backup | `~/backups/ocr-backup-20261123-004045.dump` |
| Pre-5.30.1 backup | `~/backups/ocr-backup-20261122-194312.dump` |
| Pre-5.30.0 backup | `~/backups/ocr-backup-20261122-191455.dump` |
| Pre-5.29.1 backup | `~/backups/ocr-backup-20261121-065211.dump` |
| 5.29.0 pre-deploy backup | `~/backups/ocr-backup-20261121-064246.dump` |
| Pre-cutover backup | `~/backups/ocr-backup-20261116-181526.dump` |
| Post-cutover backup | `~/backups/ocr-backup-20261116-192307.dump` |
| 5.17.5 backup | `~/backups/ocr-backup-20261116-223835.dump` |
| Final backup (post-cleanup) | `~/backups/ocr-backup-20261117-012455.dump` |
| 5.17.6 backup | `~/backups/ocr-backup-20261117-025053.dump` |
| 5.17.7 backup | `~/backups/ocr-backup-20261117-035821.dump` |
| 19 November deploy backup | `~/backups/ocr-backup-20261119-024418.dump` |
| 5.19.0 backup | `~/backups/ocr-backup-20261119-034307.dump` |
| 5.20.0 backup | `~/backups/ocr-backup-20261119-042354.dump` |
| 5.21.0 backup | `~/backups/ocr-backup-20261119-045654.dump` |
| 5.22.0 backup | `~/backups/ocr-backup-20261119-051707.dump` |
| 5.24.2 backup | `~/backups/ocr-backup-20261119-062853.dump` |
| 5.25.0 backup | `~/backups/ocr-backup-20261119-065728.dump` |
| 5.26.0 backup | `~/backups/ocr-backup-20261119-072711.dump` |
| 5.27.0 backup | `~/backups/ocr-backup-20261119-083401.dump` |
| 5.27.1 backup | `~/backups/ocr-backup-20261119-194808.dump` |
| 5.27.2 backup | `~/backups/ocr-backup-20261119-201613.dump` |
| 5.27.3 backup | `~/backups/ocr-backup-20261119-205049.dump` |
| 5.27.4 backup | `~/backups/ocr-backup-20261120-003040.dump` |
| 5.27.5 backup | `~/backups/ocr-backup-20261120-010356.dump` |
| 5.27.6 backup | `~/backups/ocr-backup-20261120-011049.dump` |
| 5.27.7 backup | `~/backups/ocr-backup-20261120-011640.dump` |
| 5.28.0 backup | `~/backups/ocr-backup-20261120-014044.dump` |
| 5.28.1 backup | `~/backups/ocr-backup-20261120-014655.dump` |
| 5.28.2 backup | `~/backups/ocr-backup-20261120-015031.dump` |
| 5.28.3 backup | `~/backups/ocr-backup-20261120-015521.dump` |
| 5.28.4 backup | `~/backups/ocr-backup-20261120-020748.dump` |
| 5.28.5 backup | `~/backups/ocr-backup-20261120-025933.dump` |
| 5.28.6 backup | `~/backups/ocr-backup-20261120-033403.dump` |
| Restore drills | **PASSED** (pre-cutover through 5.39.0) |

## 5.30.1 deployment verification

Patch release: the LTI ticket exchange no longer depends on the deployment-wide
SSO switch, so production now runs with `sso_enabled=false`. Deployed on
22 November 2026 to development and production.

| Check | Result |
|---|---|
| CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard | **passed** |
| `/api/version` | `5.30.1` on production and development |
| Backend and frontend health | **healthy** |
| Alembic | **`0050_child_privacy_defaults` (head)**; no new migration |
| Registered labs | **211** |
| `deployment_mode` | **`production`** |
| SSO switch | **`sso_enabled=false`**; `/api/auth/sso/providers` returns an empty provider list |
| LTI JWKS | **200** |
| Moodle cURL blocked hosts | **Narrowed** to the default ranges plus only `<npm-host-ip>` in `172.16.0.0/12`; JWKS fetch through Moodle's cURL wrapper **200**; `<prod-host-ip>` and `10.0.0.1` rejected |
| Pre-deploy backup | `~/backups/ocr-backup-20261122-194312.dump` |
| Restore drill | **PASSED**, same counts as 5.30.0 (67 users, 211 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,567 activity events) |
| Rollback images | `ocr-backend:pre-5.30.1`, `ocr-frontend:pre-5.30.1` |

A full interactive Moodle launch was not repeated after the switch change. The
exchange endpoint is covered by `tests/test_sso_gate.py`, which proves an
already-issued ticket is accepted with `sso_enabled=false`; provider login
endpoints still reject new SSO logins. The JWKS path Moodle needs was exercised
through Moodle's own cURL wrapper after the blocked-host narrowing and returned
`200`. The pre-change blocked-host value is kept at
`~/moodle-prod/curlsecurityblockedhosts.pre-narrow.txt`.

The Cyber DNA v3 backfill run after this deployment initially bypassed the
consent gate. 5.30.2 fixes the adapter and records the purge of the rows
belonging to learners without granted consent; see the 5.30.2 section.

## 5.30.2 deployment verification

Patch release: the Cyber DNA completion backfill applies the same consent gate
as the live completion path. Deployed on 22 November 2026 (23 November UTC).

| Check | Result |
|---|---|
| CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard | **passed** |
| `/api/version` | `5.30.2` on production and development |
| Backend and frontend health | **healthy** |
| Alembic | **`0050_child_privacy_defaults` (head)**; no new migration |
| Consent purge | **230 rows removed** for 12 learners without granted consent |
| Remaining evidence | **44 rows** for 3 consenting learners (13, 1, 194), 11 activities, 3 domains |
| Backfill re-run | **0 new rows**, 117 completions blocked by consent, 3 consenting learners |
| Affinity gate | **not met** by any consenting learner yet (learner 13: 38 observations, 3 domains, 11 activities) |
| HTTP consent/RBAC | consenting student: four `/api/dna/v3/*` reads **200**, `available: false` (1/30 labs, 2/3 domains, 3/100 observations); revoked learner: **403 `ConsentRequired`** |
| Pre-deploy backup | `~/backups/ocr-backup-20261123-004045.dump` |
| Restore drill | **PASSED** (67 users, 211 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,567 activity events) |
| Rollback images | `opencyberrange-backend:pre-5.30.2`, `ocr-frontend:pre-5.30.2` (created before the build) |

## 5.30.0 deployment verification

Post-pilot feature release: self-service password reset, pilot workspace and
RangeBox fixes, workbook cards that open the learner's current exercise, the
career-target switcher, the sidebar tools drawer, privacy-first account
defaults with age bands, and LTI instructor-role mapping. Deployed on
22 November 2026 to development and production.

| Check | Result |
|---|---|
| CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard | **passed** |
| `/api/version` | `5.30.0` on production and development |
| Backend and frontend health | **healthy** |
| Alembic | **`0050_child_privacy_defaults` (head)**; no new migration |
| Registered labs | **211** |
| `deployment_mode` | **`production`** |
| Workbook origin (8443) | **200** |
| Pre-deploy backup | `~/backups/ocr-backup-20261122-191455.dump`, SHA-256 **OK** |
| Restore drill | **PASSED**, `psql` exit 0 |
| Restored counts | 67 users, 211 labs, 2 courses, 64 enrollments, 134 completions, 497 achievements, 1,567 activity events |
| Rollback images | `ocr-backend:5.30.0`, `ocr-frontend:5.30.0`; `pre-5.29.1` tags retained |

The local image store had already discarded the images used by the running
containers (unreferenced images are garbage-collected under the containerd
store), so new `pre-5.30.0` rollback tags could not be created from them.
Rollback is by checking out `f3caa331` and rebuilding; the 5.30.0 release commit
changes only version metadata, the About inventory, generated documentation, and
the supply-chain lock relative to that tree. `scripts/tag-release-images.sh`
now tags the running images before a build; it is part of the deployment
runbook.

## 5.29.1 deployment verification

Lab preflight, ECharts instructor analytics, restore/ZIP hardening, the
211-lab content refresh, and the PostgreSQL 15 backup compatibility hotfix.
Deployed on 21 November 2026.

| Check | Result |
|---|---|
| CI, Quality checks, CodeQL, Trivy, and Security delta review | **passed** |
| `/api/version` | `5.29.1` on production |
| Backend and frontend health | **healthy** |
| Alembic | **`0050_child_privacy_defaults` (head)** |
| Registered labs | **211** |
| `deployment_mode` | **`production`** |
| Runtime / migrator roles | `ocr_runtime` / `ocr_migrator` (no superuser warning) |
| ECharts assets | `echartsTheme` and `CourseAnalytics` chunks served |
| Pre-deploy backup | `~/backups/ocr-backup-20261121-065211.dump` |
| Application backup | `ocr_backup_20261121_065350.sql` |
| PG17-only setting | **absent** from the new application backup |
| Restore drill | **PASSED**, `psql` exit 0 |
| Restored counts | 50 users, 211 labs, 125 completions, 476 achievements, 1,409 activity events |
| Rollback tags | `ocr-backend:pre-5.29.1`, `ocr-frontend:pre-5.29.1` |

The 5.29.0 deploy on `cb2f7278` was healthy and served 5.29.0, but its restore
drill exposed the PostgreSQL 17 client setting described in the 5.29.1
changelog. 5.29.1 replaces it before the production statement was finalised.

## 5.28.6 deployment verification

Admin signifier and dialog fixes, deployed on 20 November 2026.

| Check | Result |
|---|---|
| `/api/version` | `5.28.6` on prod and dev |
| Frontend unit tests | 10 files, 20 tests **passed** |
| ESLint on changed files | 0 errors |
| Production build | **succeeded** |
| Deployed bundle | `ocr-dialog-title` present in the served `index` chunk on both hosts |
| `verify-lab-builds.sh` | **0 errors** on prod and dev |
| Security delta review | **PASS** |

No schema change. Backup `~/backups/ocr-backup-20261120-033403.dump`; restore
drill passed.

## 5.28.5 deployment verification

Network-lab harness and topology fixes, deployed on 20 November 2026.

| Check | Result |
|---|---|
| `/api/version` | `5.28.5` on prod and dev |
| Offline harness, `network-12-1` … `network-12-6` | **6/6 PASS** (build, start, health, isolation, solve twice, flag, teardown) |
| `lab_harness.py --validate-all` | 211 manifests valid |
| `generate-lab-manifests.py --check` | current (211 labs, includes the previously missing ICS manifest) |
| `validate-lab.py` on the changed labs | OK |
| `security-delta-review.py` | **PASS** |
| `verify-lab-builds.sh` | **0 errors** on prod and dev |
| Workbook wiki republished | `fwctl` chapter live on prod and dev |

No schema change. Backup `~/backups/ocr-backup-20261120-025933.dump`; restore
drill passed. Deployed with `docker build` of `ocr-lab/topology-node` and the
`ocr-wiki-builder` on both hosts.

## 5.28.4 deployment verification

Clean-build test for the ICS lab, performed on 20 November 2026.

| Check | Result |
|---|---|
| No-cache prebuild | **55 s**; analyst 487 MB, guide 97.5 MB |
| SSH to analyst | connected |
| Guide | title served; 17 challenges |
| Evidence | present |
| tshark | 3.6.2 |
| TRITON workstation | lab client (ephemeral source port) |
| TriStation frames | `896` |
| Flag | `<flag>` |
| `verify-lab-builds.sh` | **0 errors** on dev and prod |

No schema change. Backup `~/backups/ocr-backup-20261120-020748.dump`; restore
drill passed.

## 5.28.3 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.28.3` | `5.28.3` |
| Startup validation | `validate_settings()` ran at lifespan start | same |
| Labs registered | 211 | 211 |
| `verify-lab-builds.sh` | **0 errors** | **0 errors** |

No schema change. Backup `~/backups/ocr-backup-20261120-015521.dump`; restore
drill passed.

## 5.28.2 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.28.2` | `5.28.2` |
| Labs registered | 211 | 211 |
| Admin request bodies | Pydantic models for restore, bulk toggle, compose, impersonation launch, stress start/cancel | same |
| `verify-lab-builds.sh` | standby prebuild running | **0 errors** |

No schema change. Backup `~/backups/ocr-backup-20261120-015031.dump`; restore
drill passed.

## 5.28.1 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.28.1` | `5.28.1` |
| Labs registered | 211 | 211 |
| Retention counts | course 1: 6/42/37/95/0/2/61; course 2: zeros | same query |
| `GET /admin/users` side effects | none (Peer Manager sync removed) | same |
| `verify-lab-builds.sh` | standby prebuild running | **0 errors** |
| Public entry | — | `200` |

No schema change. Backup `~/backups/ocr-backup-20261120-014655.dump`; restore
drill passed with 211 labs, 46 enrolments, 124 completions, 465 achievements,
and 1,386 activity events.

## 5.28.0 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.28.0` | `5.28.0` |
| Labs registered | 211 | 211 |
| ICS lab | `ot-3-1-ics-pcap-forensics`, OT level 3, public | same |
| `verify-lab-builds.sh` | standby prebuild running | **0 errors** (211 labs) |
| Public entry | — | `200` |

The new lab carries 17 guided challenges over 22 MB of licensed captures
(TRITON/TRISIS BSD-3-Clause, Industroyer2 CC BY 4.0, GOOSE FDI CC BY 4.0,
CISA ICSNPP BSD-3-Clause). Its analyst image was verified over SSH with
`tshark` returning the 896 TriStation frames, and the guide serves 17
challenges.

The standby prebuild continues to close the remaining lab-image gap; run
`bash scripts/verify-lab-builds.sh` on `.44` when it completes.

## 5.27.7 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.7` | `5.27.7` |
| Alembic | `0048_performance_indexes` (head) | `0048_performance_indexes` (head) |
| Authenticated smoke | login → `/api/auth/me` `200` → mutation `404` | same code path |
| Mutating request decode | 1 signature decode + 1 revocation check | same |
| Spawn limits | 10/minute per user (IP fallback) | same |
| Public entry | — | `200` |

No schema change. Backup `~/backups/ocr-backup-20261120-011640.dump`; restore
drill passed with 67 users, 210 labs, 2 courses, 46 enrolments, 124
completions, 465 achievements, and 1,386 activity events.

## 5.27.6 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.6` | `5.27.6` |
| Alembic | `0048_performance_indexes` (head) | `0048_performance_indexes` (head) |
| Unknown-user login | 5 × `401`, then `429` with `Retry-After: 1` | same code path |
| Production startup guards | — | completed; RLS, invariants, RBAC, ledger all installed |
| Socket proxy `EXEC` | `1` (explicit) | `1` (explicit) |
| Public entry | — | `200` |

No schema change. Backup `~/backups/ocr-backup-20261120-011049.dump`; restore
drill passed with 67 users, 210 labs, 2 courses, 46 enrolments, 124
completions, 465 achievements, and 1,386 activity events.

## 5.27.5 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.5` | `5.27.5` |
| Alembic | `0048_performance_indexes` (head) | `0048_performance_indexes` (head) |
| `WG_SERVER_ADDRESS` | `10.1.0.1` | `10.0.0.1` |
| `wg0` address | `10.1.0.1/24` | `10.0.0.1/24` |
| Client `AllowedIPs` | lab `/24` + `10.1.0.1/32` | lab `/24` + `10.0.0.1/32` |
| Public entry | — | `200` |

No schema change. Backup `~/backups/ocr-backup-20261120-010356.dump`; restore
drill passed with 67 users, 210 labs, 2 courses, 46 enrolments, 124
completions, 465 achievements, and 1,386 activity events.

Existing downloaded VPN configs must be re-downloaded to pick up the server
host route; the dev configs also change to the `10.1.0.1` server address.

## 5.27.4 deployment verification

Deployed on 20 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.4` | `5.27.4` |
| Alembic | `0048_performance_indexes` (head) | `0048_performance_indexes` (head) |
| `next_quiz` in dashboard payload | present | present |
| Built bundle contains **Take a quiz** | yes | yes |
| Public entry `https://<platform-host>` | — | `200` |
| Redis rate-limit store | replica of production | `NOAUTH` without password |

No schema change. The backup was taken immediately after the deploy and the
restore drill passed with 67 users, 210 labs, 2 courses, 46 enrolments, 124
completions, 465 achievements, and 1,386 activity events.

## 5.27.3 deployment verification

Deployed on 19 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.3` | `5.27.3` |
| Alembic | `0048_performance_indexes` (head) | `0048_performance_indexes` (head) |
| Performance indexes | 5 present | 5 present |
| Build asset | `index-Da4XZRrW.js` | `index-Da4XZRrW.js` |
| Asset cache | `public, max-age=31536000, immutable` | same |

Warm dev measurements before/after the change: `/api/labs` 77 ms → 45 ms,
student dashboard 99 ms → 77 ms, `/api/auth/me` remains around 28 ms without a
Peer Manager round-trip.

The pre-deploy production backup is
`~/backups/ocr-backup-20261119-205049.dump` (2.4 MB, 1,700 objects). The restore
drill passed with 67 users, 210 labs, 46 enrolments, 124 completions, 465
achievements, and 1,386 activity events.

## 5.27.2 deployment verification

Deployed on 19 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.2` | `5.27.2` |
| Alembic | `0047_lab_nice_metadata` (head) | `0047_lab_nice_metadata` (head) |
| Build asset | `index-ddrlmI9g.js` | `index-ddrlmI9g.js` |
| Export fix | shared download helper present | shared download helper present |

The pre-deploy production backup is
`~/backups/ocr-backup-20261119-201613.dump` (2.4 MB, 1,700 objects). The restore
drill passed with 68 users, 210 labs, 47 enrolments, 124 completions, 465
achievements, and 1,383 activity events.

## 5.27.1 deployment verification

Deployed on 19 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.1` | `5.27.1` |
| Alembic | `0047_lab_nice_metadata` (head) | `0047_lab_nice_metadata` (head) |
| NICE review endpoint | present (`401` unauthenticated) | present (`401` unauthenticated) |
| NICE lab metadata rows | 210 | 210 |
| Manual API reference | includes `POST /api/nice/labs/{lab_id}/review` | includes the same endpoint |
| Build asset | `index-fNwqPTTY.js` | `index-fNwqPTTY.js` |
| Training-stack containers | expected dev stack | none |

The pre-deploy production backup is
`~/backups/ocr-backup-20261119-194808.dump` (2.4 MB, 1,700 objects). The restore
drill passed with 68 users, 210 labs, 47 enrolments, 124 completions, 465
achievements, and 1,383 activity events.

## 5.27.0 deployment verification

Deployed on 19 November 2026 to development and production.

| Check | Development | Production |
|---|---|---|
| `/api/version` | `5.27.0` | `5.27.0` |
| Alembic | `0047_lab_nice_metadata` (head) | `0047_lab_nice_metadata` (head) |
| NICE lab metadata rows | 210 | 210 |
| NICE lab mappings | 2,484 | 2,484 |
| Manual stylesheet | 18,073 bytes | 18,073 bytes |
| Build asset | `index-DLCEIH0n.js` | `index-DLCEIH0n.js` |

The pre-deploy production backup is
`~/backups/ocr-backup-20261119-083401.dump` (2.3 MB, 1,694 objects).

## Production cutover: COMPLETE

The one-way production cutover was executed on **16 November 2026 at
19:21:54 UTC** by the platform administrator.

| Item | Value |
|---|---|
| Change ticket | `123456` |
| Approver | `<approver>` |
| Actor | `<deploy-user>` |
| Cutover record | `production_cutovers` id 1, `password_confirmed=true` |
| Evidence hash | `4f76c44efa7a30f70cb098e8da333013ce1aca79db5aee30a53bc78329afcfdf` |
| Ticket hash (SHA-256 of `123456`) | `8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92` |
| Security event | `production.cutover` #395 (critical, success) |
| Audit action | `PRODUCTION_CUTOVER` |

Post-cutover platform settings:

| Setting | Value |
|---|---|
| `deployment_mode` | **`production`** |
| `data_collection_mode` | **`production`** |
| `settings_change_ticket_mode` | **`required`** |

Settings changes now require a ticket and are recorded as revertible change
sets. The cutover cannot be reversed from the application.

## Test-account cleanup

Three unambiguous QA accounts were erased through the product erasure path
before the cutover. Real users and learner data were preserved.

| Account | Role | Result |
|---|---|---|
| `qa_tester_1114` | student | erased |
| `qa_tester_1115` | student | erased |
| `qa_release_check_20261116` | admin | erased |

- Accounts: **50 → 47**; administrators: **2 → 1**.
- Suppression ledger: 3 `committed` entries with hashed identities.
- Audit: 3 × `USER_DELETED` under ticket `123456` / `<approver>`.
- Security event: `production.test_account_cleanup` #366.

Two accounts were deliberately retained by the operator: a deployment smoke
account and one ambiguous one-off account. They are not real-user data loss
risks, but they are not production identities; remove the smoke account in
Admin → Users when convenient.

## Deployment state

- Backend: healthy, `/health` returns `200`.
- Frontend: healthy.
- Database and Valkey: healthy.
- `/api/version` returns `5.17.5`.
- Registered labs: **210**.
- Admin **System → Health → Release status** reports **Up to date** against
  `v5.17.5`.
- `ENVIRONMENT=production`.
- `OCR_DEPLOYMENT_MODE=production`.
- `OCR_AUTHZ_STRICT=true`.
- WireGuard encryption key is set.
- Cyber DNA, Career GPS, and portfolio consent defaults are **false** (opt-in).
- API docs remain disabled (`enable_api_docs=false`).

## 5.17.2 fix

`ReauthDialog.vue` posted to `/api/auth/reauth` through a client whose base URL
is already `/api`, so every re-authentication attempt hit
`/api/api/auth/reauth` and returned `404 Not Found`. This blocked the cutover's
re-auth challenge and every other re-authentication-gated action. 5.17.2 posts
to `/auth/reauth` and the regression test asserts the corrected path.

## 5.17.7 additions

- Fixed admin course management: **Manage students** now opens the Instructor
  Panel course workspace at the selected course, where the working Enroll
  Students flow lives. **View course page** opens the learner-facing page.
- Added a **Review** column to Admin > Exercises for the competency-contract
  state, with content version, review date, and flag presence in the tooltip.
- Verified with 8/8 Playwright checks from the admin path and 38/38 general UI
  smoke checks.
- Production data after the load test: the **40 `stresstest_*` accounts** were
  erased through the normal erasure path on 2026-11-17 (suppression ledger
  updated), leaving **47 accounts** (44 students, 2 instructors, 1 admin),
  **2 courses**, and **46 enrollments**.

### Saturday readiness tuning (2026-11-17)

- PostgreSQL now runs with `shared_buffers=2GB`, `effective_cache_size=24GB`,
  `work_mem=32MB`, `maintenance_work_mem=1GB`, `max_connections=200`, and
  `random_page_cost=1.1`. The running container had been using stock defaults
  because the compose override replaces the tuned `postgres` command.
- Backend scaled from **1 to 4 uvicorn workers**; the 20+20 pool keeps the
  ceiling at 160 connections under the new 200 limit. Rate-limit counters are
  shared through Valkey, so limits stay global across workers.
- A fresh pre-change backup `ocr-backup-20261117-041146.dump` was taken and
  synced off-host before the cleanup and restart.
- Prebuilt the **22 missing lab images** (3 Identity, 10 Web-11 application
  security, and 9 Windows-11 Active Directory) so a first spawn does not wait
  for an image build.
- Login and registration limits now follow the live competition window
  automatically: **40/minute** login and **20/minute** registration per IP from
  `EVENT_BURST_BUFFER_MINUTES` (default 30) before the DevFest event until the
  same margin after it, with the strict limits outside it. The check is cached
  per worker and falls back to strict limits if the database read fails.
- The RangeBox live cap is pinned to **15** (the measured ceiling) for the
  mixed-desktop event. Clear `MAX_CONCURRENT_RANGEBOXES` to return to the 75%
  setting.

## 5.17.6 additions

- Production settings UX: **Run ceiling test** now checks the ticket and reason
  before the confirmation prompt, shows an inline hint beside the RangeBox
  capacity card, highlights Production change control, and focuses the missing
  field. Verified with 16/16 Playwright checks on the production presentation.
- Workbook: added the required Analysis Questions to all 19 level-11 pathway
  pages. Coverage remains **201 of 210**.
- Achievements: `ad_pathfinder` (all nine AD exercises) and
  `appsec_architect` (all ten AppSec exercises) are live global completion
  badges, visible in the catalogue and manual.
- Manual: 53 screenshots refreshed on dev with Privacy Mode explicitly on for
  admin and instructor views; populated pending and locked demo states.
- Counts clarified: **210 registered labs** = **170 public** + **40
  course-scoped**.
- Removed the revoked `Test-api` service identity and its service credential
  (ticket `123456`); users returned to **47**.
- Validation: 909 backend tests, frontend lint/tests/build, 38/38 UI smoke
  checks, link/doc-asset/workbook/lab/quiz/security checks pass.

### Post-release content update

- Commit `e9b2c602` adds original study material for browser-side trust
  boundaries (XSS/CSRF), API security, and IoT/embedded security, plus seven
  original Web track knowledge-check questions. External platforms remain
  references only; no scenarios, questions, answers, flags, screenshots, or
  assets were copied.
- This is a content and documentation update on the 5.17.6 runtime; it does not
  change the schema, migrations, or application code.

## 5.17.5 additions

- Documentation cleanup: documentation skill, docs index, category hubs,
  archive, CODEOWNERS, SUPPORT, and PRIVACY. Current-state counts reconciled to
  **210 labs, 13 tracks, 25 tenant-RLS tables**.
- Password-prompt verification: login, re-authentication, change-password,
  account deletion, admin reset, MFA disable, and the cutover gate accept the
  correct password and reject wrong, oversized, control-character, and
  injection-shaped input.
- Live deployed check on development: correct login, re-authentication, and
  change-password returned `200`; wrong, oversized, and newline inputs returned
  `401`; the temporary verification account was removed.
- Bounded, log-safe login input and `maxlength` on password prompts.
- Manual screenshots audited for synthetic data; a refresh to the current build
  is pending demo credentials.
- Workbook: `CH_WIN11_AD_Pathway` and `CH_WEB11_AppSec_Pathway` added, raising
  coverage to **201 of 210** labs; the workbook wiki was rebuilt and the new
  chapters are served. Each of the 19 pages includes the required Analysis
  Questions.
- Pathway achievements: `ad_pathfinder` (all nine AD exercises) and
  `appsec_architect` (all ten AppSec exercises) are global completion badges,
  registered in the catalogue and covered by a regression test.
- Live harness: all **19 new pathway labs** pass one clean run. The AD solver now
  waits for the LDAP bootstrap and disables LDIF line wrapping.
- Residual smoke-test account `smoke_tester` removed; users 48 → 47, real users
  and learner data preserved.

## 5.17.3 additions

- Migration `0041_tenant_rls_legacy` extends forced tenant RLS to 16 legacy
  learner tables (25 enforced tables total).
- The 9 Active Directory (`windows-11-*`) and 10 modern application-security
  (`web-11-*`) pathway labs are implemented; the catalogue is 210 labs.
- The Community / Academic edition keeps a single `default` institution while
  the RLS backstop remains edition-agnostic.

## Verification record

- `GET /api/version` → `5.17.7`
- `GET /health` → `200`
- `alembic current` → `0041_tenant_rls_legacy (head)`
- Registered labs → `210` (170 public, 40 course-scoped)
- Release status → `current` / `v5.17.7`
- Cutover → `deployment_mode=production`, `data_collection_mode=production`
- 5.17.7 backup/restore → **PASSED** (87 users, 2 courses, 210 labs, 41 enrollments, 124 completions, 463 achievements)

## Related documents

- [Release 5 production readiness](RELEASE-5-PRODUCTION-READINESS.md)
- [Deployment runbook](DEPLOYMENT-RUNBOOK.md)
- [Validation report](VALIDATION-REPORT.md)
- [Backup and restore test](BACKUP-RESTORE-TEST.md)
- [Deployment topology and sizing](DEPLOYMENT-TOPOLOGY-AND-SIZING.md)
