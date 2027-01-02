# Documentation update backlog

Last reviewed: **2 January 2027** (Release `5.65.106`). This is the persistent
hand-off list for the next documentation pass so decisions and known gaps do not
depend on chat memory. Verify live state against the signed tag, `versions.yaml`,
and `docs/COUNTS.md` before editing.

## Completed in the 5.65.106 release pass

- Fixed the `CH_WAF01` workbook intro link to point at the published
  `docs/BUNKERWEB-WAF.md` GitHub path, removing the MkDocs missing-target
  warning from every workbook site build.
- Extended `scripts/check-links.py --mkdocs` to flag relative Markdown links
  that escape a MkDocs site's `docs_dir`, with a regression test.
- Serialized the multi-worker database startup sequence (schema, Alembic,
  seeds, integrity ledger, tenant RLS, database invariants, RBAC seed,
  security-event RLS, evidence guard) under a PostgreSQL advisory lock on the
  runtime engine, eliminating the startup DDL deadlock, with unit and
  PostgreSQL concurrency tests.
- Refreshed release metadata and artefacts to `5.65.106`, re-signed the
  supply-chain lock, deployed to development and production, and verified the
  wiki build has no missing-target warning.

## Completed in the 5.65.105 release pass

- Integrated the GoPhish phishing-simulation and vishing/voicemail-awareness
  Beginning Cybersecurity labs created on the production host, plus three
  BunkerWeb edge-WAF labs and two Active Directory labs; regenerated curriculum,
  competency, NICE, OpenMetadata, workbook-coverage, freshness, outcomes,
  badges, counts, and supply-chain metadata for 319 labs.
- Added optional BunkerWeb edge assets and runbook, external-resource evaluation
  and companion guides (AWS security tools, OWASP ASVS 4.0, AD
  Attack/Defense, awesome-list submission kit), and the OWASP CC BY-SA notice.
- Improved mobile UX across the platform shell, navigation, login/guest layouts,
  RangeBox workspace toolbar/flag dock, Workbook, and Manual-Lite; added a
  mobile contract test; corrected active documentation counts.
- Added the lab-columns discovery guard and terminal-session `stopped_at`
  invariant, switched health probes from `/wiki/` to `/login`, added a quiet
  nginx 404 for source-map probes, and sanitized the Longbox scrape target to
  the local-target convention.
- Bumped release metadata to `5.65.105`, refreshed About/CBOM/SBOM/OpenAPI/API
  manual/OpenMetadata artefacts and version references, re-signed the
  supply-chain lock, deployed to development and production from the signed tag,
  and recorded 319 registered labs on production (328 on development including
  9 extra draft test rows) with 0 stale terminal sessions.
- Known minor follow-ups for the next pass: the `CH_WAF01` workbook intro links
  to `docs/BUNKERWEB-WAF.md` outside the wiki docs tree (fix link target or
  point to the GitHub path); the production backend restarted once during
  concurrent multi-worker integrity-ledger startup DDL before becoming healthy,
  so serialize startup DDL steps under one advisory lock; consider rebuilding
  the wiki after the link fix.

## Completed in the 5.65.104 release pass

- Fixed the sign-in route collision with `public/login/` imagery by adding
  explicit nginx locations for `/login` and `/login/` in both HTTP and HTTPS
  configurations, with no-store headers.
- Changed the `/wiki/` landing auth failures to named redirect locations and
  updated `tools/wiki-gen/generate.py` so future wiki rebuilds keep the fix;
  added regression coverage in `scripts/check-nginx-security-headers.py` and
  `platform/backend/tests/test_scripts_hardening.py`.
- Bumped the release to `5.65.104`, refreshed About/CBOM/simulator
  SBOM/OpenAPI/API manual/OpenMetadata outputs and version references, re-signed
  the supply-chain lock, deployed to development and production from the signed
  tag, and cleaned the production checkout back to the tagged tree.

## Completed in the 5.65.103 release pass

- Added the deterministic, publication-safe OpenMetadata export bundle and
  privacy/relations coverage.
- Reconciled registered lab metadata and added security-event request/resource
  context; stabilized OpenMetadata source hashing across line endings.
- Moved remaining database-only route handlers off the event loop and batched
  student dashboard, instructor overview, and track quiz queries.
- Refreshed login, registration, and password-recovery pages with the shared
  branded split layout, real product screenshots using synthetic sample data,
  compact mobile thumbnails, and WebP brand assets; refreshed Manual-Lite guest
  screenshots.
- Added the optional advisory-only SOC copilot service with deterministic
  fallback, static policy checks, tests, and the homelab/external-track guide
  adapted from `philfunk/cyber-range` (MIT).
- Added the offline Nuclei scan planner and wired it into the tool catalogue,
  sidebar, active-lab toolbar, tools page, manual, and documentation map.
- Refreshed version metadata, OpenAPI/API manual, About inventory, CBOM, and
  simulator SBOM to `5.65.103`; deployed to development and production and
  recorded evidence in `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 5.65.101–5.65.102 image and lab-runtime pass

- **5.65.101:** fixed `RangeBox/Dockerfile` to install `python-snap7` from
  PyPI after Kali dropped `python3-snap7`; built
  `opencyberrange/rangebox:full`, `opencyberrange/ubuntubox:latest`, and
  `opencyberrange/remnuxbox:noble` on both hosts.
- Provisioned the missing local target images `ocr-metasploitable2:latest`,
  `ocr-ubuntu-memory:latest`, `ocr-network-tap:latest`, and
  `ocr-lab/topology-node:latest`; pulled the pinned nginx, OpenWrt, and
  OpenSearch images; post-install is now 0 warnings on both hosts.
- **5.65.102:** fixed desktop image selection (`utils/rangeboxImage.js`) so
  Malware labs launch REMnux, OT/S7comm/Modbus/Metasploit launch Kali, and the
  Launch default matches the panel label.
- Fixed `audit-lab-tools.py` shell quoting (RangeBox full now reports 0
  missing declared tools), fixed the live-memory test to read binary
  `/proc/*/environ` with `grep -a`, and hardened `lab_harness.py` with KVM
  device injection, host `LABS_HOST_PATH`, unlisted-listener wait, and
  stateful repeat-solve handling.
- Verified 8 selected production labs with the live harness (OT, Malware,
  Forensics, Metasploit, Network topology) and 21/21 Playwright checks on
  development for `malware-1-7-embedded-js-worddoc-inetsim` (REMnux RangeBox +
  network tap) and `metasploit-1-1-workspace-and-modules` (Kali RangeBox).
- Refreshed version metadata, OpenAPI/API manual, About inventory, CBOM, and
  simulator SBOM to `5.65.102`; deployed to development and production and
  recorded evidence in `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 5.65.100 bind-mount repair pass

- Corrected 84 shipped lab compose files (all 82 ready-lab simulators plus
  `network-2-6-wstunnel-c2-tunneling` and `network-12-6-appliance-segment`) to
  use `${LABS_HOST_PATH}/...` bind sources, fixing simulator containers that
  failed with `IsADirectoryError` because Docker created root-owned
  `/labs/...` directories on the host.
- Hardened `validate_lab_compose()` to reject relative bind sources and volume
  interpolation other than `${LABS_HOST_PATH}/...`; added regression tests and
  catalogue-wide compose coverage.
- Verified `detection-1-1-windows-event-triage` and
  `platform-1-1-docker-container-security` with a Playwright browser
  walkthrough on development (30/30 checks; launch, workspace, workbook,
  invalid and correct flags, completion celebration) and cleaned up the
  temporary student account and lab containers.
- Refreshed version metadata, OpenAPI/API manual, About inventory, CBOM, and
  simulator SBOM to `5.65.100`; deployed to development and production
  (production lab discovery refreshed 312 definitions) and recorded evidence
  in `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 5.65.99 security-hardening pass

- Added an explicit HTML-only DOMPurify profile for rendered markdown,
  forbidding forms, style blocks, inline styles, SVG, and MathML, with a
  regression test.
- Refined `scripts/audit-lab-isolation.py` to inspect declared lab target
  fields and added regression coverage; the real catalogue now reports 0
  critical findings.
- Fixed `scripts/lint_sql_safety.py` BOM handling and annotated validated
  identifier SQL sites with `# sql-safe`; the SQL-safety check now passes.
- Refreshed version metadata, OpenAPI/API manual, About inventory, CBOM, and
  simulator SBOM to `5.65.99`; recorded deployment verification in
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 5.65.98 reliability and security pass

- Fixed `scripts/ensure-platform.sh` watchdog lock handling (descriptor opened
  in the current shell and non-conflict `flock` errors now fail loudly) and
  verified scheduled runs log `platform healthy; no action` on both hosts.
- Fixed data-integrity review scope in `db_integrity.py`, the admin review
  endpoint, and `AdminSystemIntegrityPanel.vue`: reviews cover only writes in
  their recorded window and new unattributed writes reopen the warning/form.
- Hardened `hasRole()` against unknown/prototype role names.
- Ran security delta, safe URL/headers/CSP, privacy, dependency (`npm audit`
  0; `pip-audit` Pillow CVE-2026-137940 accepted as `DEP-01`), Bandit,
  SQL-safety, isolation, minor-safe, malware governance, and Windows artifact
  checks; recorded the accepted dependency exception in
  `docs/TRACKED-EXCEPTIONS.md`.
- Refreshed version metadata, OpenAPI/API manual, About inventory, CBOM, and
  simulator SBOM to `5.65.98`; recorded deployment verification in
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 5.65.97 release pass

- Added a deterministic CycloneDX 1.6 CBOM (`platform/backend/app/data/about/sbom/cbom.json`)
  and generated summary `docs/CBOM.md`, plus `ready-labs-simulator.cdx.json`, and
  wired both `--check` gates into Quality checks.
- Refreshed `THIRD_PARTY_NOTICES.md` and the About licence copies for the
  ready-labs simulator and tooling (curl, jq, Python 3, BIND MPL-2.0), updated
  the active release key fingerprint, and regenerated the full frontend SBOM.
- Aligned active docs to 312 lab definitions / 20 tracks / 301 workbooks /
  264 public / 47 course / 1 draft and the 238-rotating / 74-static flag split,
  including `docs/README.md`, `docs/CATALOGUE-COVERAGE.md`, `docs/FLAG-EXPOSURE.md`,
  `docs/SUPPORTED-VERSIONS.md`, the onboarding overview, and manual pages.
- Added `docs/RELEASE-6.0-REHEARSAL.md` and refreshed the `docs/_project_overview`
  pack to `5.65.97`.
- Recorded the `v5.65.97` deployment verification in
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Completed in the 28 December verification pass

- Refreshed `docs/COUNTS.md` registered-lab counts to production **312** and
  development **321** (verified against both live databases after the
  `5.65.95` discovery run) and noted the pre-discovery 223/232 baseline.
- Regenerated `docs/LAB-FRESHNESS.md` for the 312-lab catalogue (0 stale, 306
  provisional difficulty-evidence rows, 0 promotion candidates).
- Corrected stale active-catalogue counts in `docs/NAVIGATION-CONTRACT.md`
  (312 competency contracts), `docs/RELEASE-TEST-PLAN.md` (230 reviewed / 82
  pending SME attestation), and `docs/TRACK-NON-TERRESTRIAL-SECURITY.md` (NTN
  contracts now baseline-derived). `docs/LAB-TOOL-AUDIT.md` remains a dated
  2026-11-30 snapshot and now carries an explicit note to rerun
  `scripts/audit-lab-tools.py`.
- Recorded the 28 December verification pass in
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`: live health, container memory,
  database connections, backups, timers, 1,026 backend tests passed / 679
  DB-skipped, 331 frontend tests passed, lint/i18n/a11y/bundle budgets, npm
  and OSV dependency scans clean, docs map/links/publication audits clean.
- Refreshed `docs/_project_overview/` (`README.md`, `INFRASTRUCTURE.md`,
  `NETWORK-MAP.md`, `SOFTWARE-METADATA.md`, `software-metadata.json`) to
  release `5.65.95`: API contract 556 paths / 624 operations, PostgreSQL 17,
  package-lock-aligned frontend versions, and current release/signed-tag
  metadata. The "latest available" column remains the 26 November 2026
  snapshot, as noted in the file.
- Aligned `versions.yaml` with `requirements.txt` and
  `platform/frontend/package-lock.json`: backend additions/updates
  (PyYAML 6.0.4, PyOTP 2.12.3, `python-dateutil`, `websocket-client`,
  `webauthn`), declared frontend ranges, and 11 locked frontend versions plus
  the previously missing dependency entries. Regenerated
  `supply-chain.lock.json` and re-signed its detached signature with the
  release key.
- Removed the tracked duplicate `.onboarding-docs.zip` archive (the
  `.onboarding-docs/` folder remains the source of truth), as recommended in
  [Repository polish and cleanup](reviews/REPO-POLISH-AND-CLEANUP-2026-12-22.md).
- Refreshed backend and frontend dependencies within the supported-major
  policy: FastAPI 0.170.1, Uvicorn 0.58.0, SQLAlchemy 2.1.10, psycopg 3.3.11,
  pwdlib 0.4.2, bcrypt 5.1.0, python-multipart 0.0.37, pydantic-settings
  2.16.4, email-validator 2.4.0, PyYAML 6.0.5, APScheduler 3.11.4, PyOTP
  2.12.5, webauthn 3.1.0, redis 8.2.1, qrcode 8.3.1; dev tools mkdocs-material
  9.8.3 and ruff 0.17.8, with the docs toolchain pins (mkdocs-material 9.8.3,
  pymdown-extensions 13.1.2, PyYAML 6.0.5) aligned in
  `platform/wiki-builder/Dockerfile` and the Quality/docs-publish workflows;
  refreshed the four changed MkDocs Material inline-script hashes in
  `tools/wiki-gen/csp-script-hashes.txt` (14 distinct hashes across 637 pages,
  0 inline event handlers); frontend lockfile updated within existing ranges
  (Vue 3.5.48, vue-router 5.7.7, axios 1.23.0, DOMPurify 3.5.2, marked
  18.4.4, Vite 8.4.6, ESLint 10.17.0, and related plugins). cryptography stays
  on 50.0.2 because 51.0.1 is a major upgrade needing its own wave.
- Adopted FastAPI 0.170 lazy included-router contexts in
  `app/security/route_audit.py` so route protection and object-route manifest
  tests still see every effective route; refreshed `docs/_project_overview/openapi.json`
  and `API-CAPABILITIES.md` for the new `format: binary` upload schema fields.
- Regenerated the About inventory, licence copies, build metadata, and
  backend/frontend CycloneDX SBOMs (`about.json`, `build.json`, `sbom/`), and
  updated `LICENSING.md` current release status to `5.65.95`.
- Refreshed `docs/_project_overview/SOFTWARE-METADATA.md` and
  `software-metadata.json` pinned/current and latest-available columns from
  PyPI and the npm registry (runtime latest snapshot remains 26 November 2026).
- Implemented the Release 6.0 recovery-code-used notification: a best-effort
  security email on recovery-code login, step-up verification, reauthentication,
  and admin MFA-reset reauthentication, with `notify_recovery_code_used` and
  `mail_template_recovery_code_used_*` settings; updated
  `AUTH-HARDENING-6.0.md`, `AUTH-LIFECYCLE.md`, and `RELEASE-6-SCOPE.md`.

## Completed in the 22 December pass

- `Manual-Lite/`:
  - `index.md`, `VERSIONS.md`, prerequisites, architecture, system requirements,
    browsing exercises, profile, Career Atlas/Momentum, knowledge checks,
    admin overview, lab management, disk management, platform settings,
    professional, and enterprise pages updated to Release `5.65.78` (then
    version-bumped through `5.65.80` for subsequent releases).
  - Added `02_Student_Guide/35_External_Credentials.md` and its nav entry.
  - Refreshed the live screenshot set against development with synthetic demo
    accounts (`demo_career_ready`, `demotest_instructor_01`,
    `demo_shots_admin`) and Privacy Mode on; added
    `02_Student_Guide/img/profile-external-credentials.png`; refreshed the
    active-lab, instructor, admin, and workbook captures.
  - Removed stale count/version/OS claims and the old "VPN is required" framing
    from system requirements.
  - Updated `scripts/ui-manual-screenshots.mjs` to support
    `UI_BROWSER_EXECUTABLE` for cached Chromium and to capture the external
    credentials panel.
- `.onboarding-docs/`:
  - Updated all pages for PostgreSQL 17 and migration head
    `0082_external_credentials`.
  - Corrected stale routes/views (Exercises → `Curriculum.vue`, events →
    `Competitions.vue`/`CompetitionDetail.vue`, LTI callback →
    `SsoCallback.vue`, `/rangebox` query form, profile tabs, admin tabs, public
    pages, workbook management view).
  - Added the external-credentials backend feature page, updated Cyber DNA/GPS
    versions (`2026.15` / `2026.3` / navigation `1.1`), quiz counts, scoreboard
    wording, release/deploy procedure, CI workflow list, and links to this
    backlog and the workspace MVP plan.
- `docs/`:
  - Added [All-pages skill review and recommendations](reviews/ALL-PAGES-SKILL-REVIEW-2026-12-22.md),
    [Backend security and performance review](reviews/BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md),
    [Release safety and operations recommendations](reviews/RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md),
    [Repository polish and cleanup recommendations](reviews/REPO-POLISH-AND-CLEANUP-2026-12-22.md),
    [CI enforcement, secrets hygiene, and privacy operations recommendations](reviews/CI-SECRETS-AND-PRIVACY-RECOMMENDATIONS-2026-12-22.md),
    [Compliance, post-quantum, and vector search recommendations](reviews/COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md),
    [Vector and embedding security lab recommendations](reviews/VECTOR-AND-EMBEDDING-SECURITY-LABS-2026-12-22.md),
    [Student Lab Workspace MVP](STUDENT-LAB-WORKSPACE-MVP.md), and this backlog.
  - Removed the stale generated project overview zip bundle.
  - Sanitised live address/email/account examples in
    `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`, `docs/V2-24.04-BUILD-OUT.md`,
    `docs/archive/UI-VERIFICATION.md`, and training passwords in the topology,
    sandbox, Moodle-LTI showcase, and training-ecosystem pages.
  - Updated active counts in `docs/COUNTS.md`, `docs/README.md`,
    `docs/CATALOGUE-COVERAGE.md` (added Space), `docs/COMPETENCY-FRAMEWORK.md`,
    `docs/CAREER-READINESS-AND-GPS.md`, `docs/RELEASE-6-SCOPE.md`,
    `docs/CYBER-LEADERSHIP-PATHWAY.md`, `docs/CYBERTITAN-PARTNERSHIP.md`,
    `docs/GRADUATION-AND-CONTRIBUTION.md`, and `docs/DEPLOYMENT-RUNBOOK.md`.
  - Moved the stale generated 5.30.2 `status-dashboard.md`/`.json` snapshot to
    `docs/archive/status-dashboard-5.30.*`, updated links, and set
    `docs/status-hosts.json` expected versions to `5.65.80`.
  - Refreshed `docs/MANUAL-SCREENSHOTS.md` for `UI_BROWSER_EXECUTABLE`, the
    external-credentials capture, the admin attention landing, and current
    counts. Regenerated the documentation register with
    `documentation_map.py --write`.

## Completed in the route-protection and Alembic pass

- **Generated route-protection gate:** `platform/backend/tests/test_route_protection.py`
  audits every OpenAPI `/api` operation against runtime auth/permission
  dependencies and the reviewed 41-entry allowlist in
  `platform/backend/app/security/public_routes.json`; it also fails on stale
  allowlist entries and OpenAPI/runtime route drift. The audit helper lives in
  `platform/backend/app/security/route_audit.py`.
- **Alembic consolidation:** revision `0083_inline_schema_parity` replaces the
  legacy inline startup schema block in `app/main.py`; startup now runs Alembic
  immediately after `create_all` under the schema advisory lock, fails closed in
  production on migration failure, and has no inline `ALTER TABLE` statements
  left in `main.py`. `test_alembic_baseline.py` guards both the single head and
  the no-inline-DDL rule.
- **Documentation/onboarding:** updated `docs/DATABASE-MIGRATIONS.md`,
  `.onboarding-docs/database/migrations.md`,
  `.onboarding-docs/backend/features/roles-and-admin/README.md`,
  `.onboarding-docs/testing-and-quality-gates.md`, `docs/ARCHITECTURE.md`, and
  `docs/UPGRADE-WAVES.md` for the new migration head and route gate. The
  `5.65.79` release/deployment record and `Manual-Lite/VERSIONS.md` were updated
  in that release; the next docs pass starts with the items below.

## Completed in the event-loop hashing pass (5.65.80)

- Moved Argon2 password hashing and verification off the uvicorn event loop in
  `routers/auth.py`, `routers/admin.py`, `routers/setup.py`, and
  `routers/settings.py` using `run_in_threadpool` for hash work inside async
  handlers.
- Converted `login`, `delete_my_account`, `disable_mfa`, `reauthenticate`, and
  `production_cutover` to sync FastAPI handlers so they run in the threadpool.
- Added `set_user_password_hash()` in `app/auth.py` to share the rehash stamp
  and security-version bump for precomputed hashes.
- Focused auth/session/MFA/setup/admin tests: 104 passed; ruff passed.
- Remaining next backend work: P1 DB-only `async def` handlers to `def`, P5
  Docker/file blocking work, P3/P4 pagination/N+1, P6/P8 background/caching,
  and S1-S6 security follow-ups.

## Completed in the sync-handler pass (5.65.81)

- Converted 370 no-await `async def` route handlers across 42 files to sync
  `def` handlers (FastAPI runs them in the threadpool); reverted four helpers
  that async endpoints await (`course_overview`, `course_exercises`,
  `get_vpn_config`) and updated one direct-call unit test.
- Full backend suite: 1,666 passed, 4 skipped; ruff passed.
- Remaining backend work: P5 blocking Docker/file work in the remaining async
  handlers (RangeBox VNC/launch and upload routes), S1-S3 public limits/WS
  ticket fallback/shorter access tokens, P5/P6/P8 and frontend P0 fixes.

## Completed in the P5/S1-S3 pass (5.65.82)

- P5: wrapped RangeBox standalone launch, bridge/IP probes, and VNC relay
  Docker probes in `run_in_threadpool`; made ZIP/backup/report upload handlers
  sync and read the spooled upload file directly.
- S1: added per-IP limiter decorators to Open Badges public routes, public
  config/community events, public competition view, and shared portfolio reads.
- S2: WebSocket relays accept only single-use tickets; removed raw JWT query
  auth fallback and added active/approved/locked checks.
- S3: changed `JWT_EXPIRATION_HOURS` default from 24 to 1 hour in config,
  `.env.example`, and both Compose files; updated auth/token docs.
- Focused checks: 115 selected backend tests passed (open badges/wiki/vpn/jwt
  plus competitions/portfolio/rangebox/workbook/upload/admin/auth/report
  verification); ruff passed.

## Completed in the confirmation/prompt migration (5.65.85)

- Replaced all remaining native `confirm()`/`prompt()` sites across views and
  components with `useConfirm()` and the app-wide `ConfirmHost`/`ConfirmDialog`.
  Confirmations name the object and use danger styling where destructive;
  prompts have labelled inputs and minimum-length validation; cancel resolves
  `false`/`null`. Export-reason prompts now await the same dialog.
- Added `useConfirm`/`ConfirmHost`, prompt-mode `ConfirmDialog`, and
  `requireExportReason` tests; frontend suite 298 passed, lint 0 errors,
  i18n/a11y baselines unchanged and green, build and bundle budget passed.
  The frontend P0 review items (scoreboard privacy, broken links, native
  confirms/prompts, clickable non-controls, modal focus) are complete.

## Completed in the dialog/keyboard pass (5.65.84)

- Extended `v-modal-dialog` with `[data-autofocus]` and hidden/inert filtering,
  then applied it to ConfirmDialog, CommandPalette, GuidedTour, ReauthDialog,
  and PulseSurveyModal for initial focus, Tab trapping, Escape close, and focus
  restoration. GuidedTour no longer advances on global Enter.
- Converted instructor invite-code copy, removable course pills, and the
  Diagnostic Log heading to native keyboard controls with accessible labels.
- Added directive and component regression tests; frontend suite 291 passed,
  lint 0 errors, i18n/a11y baselines lowered and passing, build and bundle
  budget passing. Remaining P0: native confirm/prompt migration.

## Completed in the frontend P0 pass (5.65.83)

- Restricted the legacy course scoreboard and achievements listing endpoints to
  course staff, and removed learner `scoreboard_rank` computation/display and
  dead Course.vue scoreboard markup. Added 12 regression tests in
  `test_course_scoreboard_privacy.py`.
- Fixed CommandPalette Evidence notebook link to `/my-evidence` and removed dead
  `/studio` instructor-panel navigation; cleaned the stale add-exercises hint
  copy that still advertised templates/AI/fork.
- Corrected Discover privacy/duration copy and Impact provisional-points copy.
- Made WorkbooksLanding cards keyboard-operable and added aria-label/aria-pressed
  to ChangePassword visibility toggles.
- Frontend checks: lint (0 errors), i18n and a11y baselines passed (both
  decreased), 281 Vitest tests passed; focused backend regression 31 passed.
  Remaining P0: native confirm/prompt migration and modal focus/trap work.

## Completed in the screenshot/manual pass (5.65.87)

- Refreshed `profile-cyber-gps.png` and `profile-cyber-gps-signal.png` from the
  synthetic `demo_career_ready` account after granting `cyber_gps` consent
  through the API; no real learner account or data was used.
- Recaptured `admin-edit-lab.png`, `admin-edit-compose.png`,
  `admin-create-lab.png`, and `admin-disk.png` as the TOTP-enrolled development
  admin (`dummyadmin`) after fixing the admin modal binding regression in
  5.65.86. The compose figure uses a lab without a literal flag, and Disk
  Management waits for its usage cards.
- Extended `scripts/ui-manual-screenshots.mjs` with `career-gps` and
  `admin-modals` targeted refreshes, TOTP admin login, a safe compose-lab
  search, and the disk-usage wait; documented in
  [MANUAL-SCREENSHOTS.md](MANUAL-SCREENSHOTS.md).
- Manual consistency sweep updated Admin navigation labels and routes
  (`Exercise library`, `Platform settings`, `System health`, legacy
  `/admin?tab=labs` aliases), Platform settings category and save-button copy,
  instructor import/create steps, and the Career GPS fading-signal caption.

## Next documentation pass

1. **Docs register maintenance**:
   - The documentation register is honest: almost every active page is still
     marked `unreviewed` with 0 overdue. Complete `DOCUMENT-REVIEW-FORM.md`
     reviews in batches, starting with active policy/runbook/architecture pages.
   - Consider archiving top-level point-in-time review snapshots once their
     links are redirected to `docs/archive/`; do not leave two current pages
     disagreeing.
   - Generate a fresh live status snapshot on an operator machine when needed
     (the 5.30 snapshot is archived).
   - Regenerate review PDFs after source edits (`scripts/generate-review-pdfs.py`)
     or remove duplicate PDFs if they are no longer used as sign-off artifacts.
2. **Onboarding checks to keep in routine**:
   - Run `python scripts/check-links.py .onboarding-docs` after edits.
   - Update `.onboarding-docs/` in the same release when a route, service,
     migration head, or runtime version changes.
   - Keep the link from `.onboarding-docs/frontend/features/lab-workspace` to
     the workspace MVP plan current as the plan evolves.
3. **Documentation of the next UI change**:
   - When the workspace MVP/rangebox fixes land, update
     `Manual-Lite/02_Student_Guide/06_Working_Inside_a_Lab.md`,
     `04_Admin_Guide/29_Cyber_DNA_And_RangeBox.md`,
     `Manual-Lite/VERSIONS.md`, and the onboarding lab-workspace page together.
   - Add release notes to `CHANGELOG.md` and `docs/RELEASES.md` (the last
     releases used one entry per release).

## Open UI/content items to carry into the next implementation pass

These are the actionable items from
[All-pages skill review and recommendations](reviews/ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
and the
[Backend security and performance review](reviews/BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
that need documentation or onboarding updates when fixed.

### Backend security and performance (implement next, then document)

The backend review was static analysis only; confirm every candidate before
changing code, measure first, and then update `.onboarding-docs/backend/`,
`docs/ARCHITECTURE.md`, deployment/runbook notes, and release notes.

- **P1/P2 (high):** move synchronous DB work and Argon2 password hashing off
  the uvicorn event loop (threadpool or `def` handlers; budget workers against
  `max_connections`), then document the worker/pool formula.
- **P5:** move blocking Docker SDK and file work in async handlers to the
  existing `run_in_executor` pattern or `def` handlers.
- **S1/S2/S3:** rate-limit and cache public badge/verification endpoints; retire
  the WebSocket `?token=` JWT fallback and use the same locked/approved checks;
  move access-token lifetime from 24 hours to 15-60 minutes using the existing
  refresh flow.
- **P3/P4/P6/P7/P8:** adopt pagination limits, batch N+1 queries after
  measurement, move PDF/image generation to cached/background work, move inline
  startup `ALTER TABLE` statements into Alembic, and add short-TTL public
  caches.
- **S4/S5/S6:** guard LTI outbound fetches against link-local/metadata
  addresses, assert SQL identifiers against allowlists or quote them, and
  stream/background large user exports.
- **Verification:** follow the review's measure-first loop (request timing and
  query counts, event-loop lag, staging load test with concurrent sign-in and a
  live RangeBox, `pg_stat_statements`/`EXPLAIN`, and unauthenticated route rate
  checks).
- **Release safety priorities:** the
  [release safety and operations recommendations](reviews/RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md)
  name the **generated route-protection test** and the **Alembic migration move**
  as the first two cuts, followed by readiness checks, startup config refusal,
  a repository release checklist, upgrade/restore drills, and feature-flag and
  compatibility policies. Update the deployment runbook, upgrade guide, and
  onboarding pages in the same change when these land.

### Repository polish, cleanup, and content

The
[repository polish and cleanup recommendations](reviews/REPO-POLISH-AND-CLEANUP-2026-12-22.md)
cover finishing open fixes, splitting oversized frontend/backend files, shared
UI/error/backend helpers, root-folder tidying (policy files under
`docs/policies/`, box and content folders grouped), code hygiene (logging,
Prettier/editorconfig, ruff/type checks, lint ratchets), terminology and content
consistency, and the pre-release final pass. Do the root tidy and changelog
single-source-of-truth check first; the review's verification notes record that
`docs/README.md` already has a start-here index and `CHANGELOG.md` was current
through 5.65.77 and later releases.

### Governance, compliance, crypto, and vector search

The
[CI enforcement, secrets hygiene, and privacy operations recommendations](reviews/CI-SECRETS-AND-PRIVACY-RECOMMENDATIONS-2026-12-22.md)
and
[compliance, post-quantum, and vector search recommendations](reviews/COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md)
cover:

- **CI enforcement:** cleanup rules table with check ownership, branch
  protection/ruleset requirements, CODEOWNERS for sensitive paths, report-only
  rollout of new gates, and secret-scanning/branch-protection settings that live
  in GitHub rather than the repository.
- **Secrets and incident response:** ignore rules, pre-commit and GitHub push
  protection, rotate-first history cleanup with `git filter-repo`, signed-lock
  re-signing, a "secret pushed" runbook, and a full-history scan.
- **Privacy erasure operations:** an Article 17-style request/intake, data map,
  decision record, repository-specific rules, execution runbook, completion
  record, reply template, restore/ledger re-application, and quarterly test.
- **Regulatory readiness (not legal advice):** EU AI Act, CRA, GDPR, Canada
  Bill C-36, Ontario rules; data/AI inventory, human oversight/appeals, 24-hour
  vulnerability handling, SBOM/VEX, privacy features, minors' safeguards,
  procurement documents, accessibility, audit transparency, and per-tenant
  configurability.
- **Post-quantum migration:** cryptographic inventory and CI check, hybrid TLS
  (X25519MLKEM768) at nginx, WireGuard PSKs, crypto-agility layer and `v2`
  envelope, allowlists, long-lived signature planning, and 2031/2035 targets.
- **Vector search (pgvector):** public-content semantic/hybrid search first,
  then instructor duplicate/tag suggestions and support matching, then grounded
  assistant/recommendations after governance; keep embeddings of personal data
  under tenant isolation, erasure, retention, and subject-access export. Apply
  the same pgvector-first approach to the separate investigation/discovery
  platform when its repository is confirmed, storing vectors beside findings,
  evidence, detector text, and asset metadata with tenant/role filters first.

### AI and vector/embedding security labs

The
[vector and embedding security lab recommendations](reviews/VECTOR-AND-EMBEDDING-SECURITY-LABS-2026-12-22.md)
record a ten-lab OWASP LLM08:2025 roadmap for the catalogue: exposed vector
database, cross-tenant leak, knowledge-base poisoning, indirect prompt
injection via retrieval, embedding inversion, permission-aware retrieval
bypass, hub documents, patch-and-contain, RAG regression testing, and a
threat-modelling capstone. Start with labs 1-2 (no LLM required, existing
isolation), then poisoning and the CI-testing capstone. Requirements: synthetic
data only, deterministic observations where possible, pre-baked images with
local models, no real vector databases/services, conservative CVE labelling, and
verify open-source licences/maturity before adopting. When labs are authored,
add the "AI and data-layer security" competency strand, update the catalogue
counts and quiz banks, and document the new labs in `Manual-Lite/`, `Workbook/`,
and `docs/COUNTS.md`.

### Frontend and workspace

- Legacy course scoreboard dead code and learner `scoreboard_rank` privacy
  conflict.
- `CommandPalette` `/evidence` link → `/my-evidence`; `InstructorPanel` `/studio`
  route gap.
- Native confirm/prompt migration to the shared dialog pattern.
- Keyboard/focus fixes: workbook cards, instructor clickable headings/pills,
  ChangePassword icon buttons, CommandPalette/GuidedTour/ReauthDialog/
  PulseSurveyModal/ConfirmDialog focus contracts.
- Discover privacy/duration copy, Impact provisional-points copy.
- RangeBox standalone extend guard, RangeBox theme tokens, and workspace MVP
  plan (`docs/STUDENT-LAB-WORKSPACE-MVP.md`).
- Consider the unaddressed frontend recommendations from the 22 December all-pages review:
  monolith extraction (`Admin.vue`, `InstructorPanel.vue`, `TrackDetail.vue`),
  shared `useSession()` composable, setup-check retry, `useConfirm()`, error
  taxonomy, chunk-size guardrail after a baseline, and token/theme pass.

## Capture operational notes (do not repeat mistakes)

- Use the development host only, never production. Create/use synthetic demo
  accounts and restore any temporary password/policy changes afterwards.
- When capturing against a development host through an SSH tunnel, bind local
  443 to the host HTTPS port rather than a high port: nginx
  wiki redirects use `https://localhost/login`, so a nonstandard port makes
  workbook popups land on the SPA/login instead of the workbook.
- For a temporary admin capture on development, `must_change_password` blocks
  every admin page with Change Password; clear it only for the synthetic capture
  account and restore it. Also disable a demo admin passkey and temporary MFA
  enrollment gate only if needed, then restore the saved password hash, passkey
  row, `must_change_password`, and `mfa_required_roles` immediately after.
- Set `UI_MANUAL_PRIVACY=1` when the host has non-synthetic accounts. Review
  every changed PNG for PII before committing.
- The 22 December capture restored the demo accounts and `mfa_required_roles`
  after use; verify the dev settings match the original values if you repeat it.
