# Changelog

All notable changes to OpenCyberRange are recorded here.

## [5.65.106] - 2027-01-02

### Fixed

- **Multi-worker startup deadlock:** schema initialization, Alembic, seed
  steps, the integrity ledger, tenant RLS, database invariants, RBAC seed,
  security-event RLS, and the evidence guard now run under one session-level
  PostgreSQL advisory lock per worker start. Uvicorn workers can no longer
  deadlock on overlapping startup DDL (which caused a transient production
  backend restart on first boot).
- **Workbook wiki link:** the `CH_WAF01` introduction now links to the
  published `docs/BUNKERWEB-WAF.md` GitHub path instead of escaping the MkDocs
  docs tree, removing the repeated wiki build warning.
- **Docs link gate:** `scripts/check-links.py --mkdocs` now flags relative
  Markdown links that resolve outside a MkDocs site's `docs_dir`.

## [5.65.105] - 2027-01-02

### Added

- **Optional BunkerWeb edge WAF and labs:** added `deploy/bunkerweb/` with
  digest-pinned BunkerWeb 1.6.20 and scheduler Compose assets (detect-only
  ModSecurity defaults, loopback management ports), `docs/BUNKERWEB-WAF.md`,
  and three deterministic Web-track labs (`web-13-1-bunkerweb-edge-baseline-tuning`,
  `web-13-2-bunkerweb-crs-tuning-exceptions`,
  `web-13-3-bunkerweb-edge-incident-triage`) with workbook pages and tester
  manifests. BunkerWeb remains an optional separate AGPL-3.0 edge, not bundled.
- **Active Directory and social-awareness labs:** added
  `windows-11-11-ad-trust-sidhistory`, `windows-11-12-ad-gpo-persistence`,
  `beginning-cybersecurity-4-3-phishing-simulation-operations`, and
  `beginning-cybersecurity-4-4-vishing-voicemail-awareness` with simulator
  fixtures, workbook pages, quizzes, and tester manifests; extended the AD
  pathway and companion guides.
- **External resource evaluation:** documented evaluation decisions and licence
  boundaries for AWS security tooling, OWASP ASVS 4.0, OSINT, static analysis,
  and reverse-engineering lists in `docs/INTEGRATION-EVALUATION-2027-01.md`,
  `docs/AWS-SECURITY-TOOLS-COMPANION.md`, `docs/OWASP-ASVS-4.0-LAB-MAP.md`,
  `docs/AD-ATTACK-DEFENSE-COMPANION.md`, and
  `docs/AWESOME-LIST-SUBMISSIONS.md`. Added the OWASP ASVS CC BY-SA notice.
- **Mobile UX:** compact, touch-friendly platform shell and navigation,
  thumb-reachable RangeBox toolbar and flag dock, readable Workbook and
  Manual-Lite tables/code/links, compact guest login layouts, and positive
  "Open phone workspace" guidance.

### Changed

- **Lab discovery schema guard:** `discover_labs.py` now inspects the existing
  `labs` columns before running `ALTER TABLE`, eliminating recurring
  `must be owner of table labs` errors when the runtime role does not own the
  schema.
- **Session cleanup invariant:** startup DB invariants backfill `stopped_at`
  for terminal (`stopped`, `expired`, `error`) lab sessions left open by older
  cleanup paths.
- **Quieter monitoring and logs:** health probes use `/login` instead of the
  `/wiki/` redirect endpoint, and nginx returns a quiet 404 for `.map`
  source-map probes. Updated `docs/ECOSYSTEM-TOOLING-MAP.md` with the
  container/runtime tooling evaluation and BunkerWeb staging pilot notes.

## [5.65.104] - 2026-12-31

### Fixed

- **Sign-in route and workbook redirect:** `nginx.conf` and `nginx-ssl.conf`
  now serve the SPA entry point for `/login` and `/login/` even though
  `public/login/` holds login imagery, instead of returning 403 from the static
  directory. The `/wiki/` landing location now uses named redirect locations so
  its 401/403 responses send a real `Location` header, and the wiki generator
  emits the same blocks on future rebuilds. This restores the sign-in page and
  fixes the `ocr-monitor` `workbook-8443` check after a frontend rebuild.

## [5.65.103] - 2026-12-31

### Added

- **Optional SOC copilot service and homelab guide:** `services/soc-copilot/`
  adds a local, advisory-only Wazuh alert triage helper with deterministic
  fallback, untrusted-alert prompt framing, strict model-output validation, and
  loopback-only container defaults, adapted from `philfunk/cyber-range` (MIT).
  `docs/HOMELAB-EXTERNAL-TRACKS.md` maps optional Wazuh, WAF/Juice Shop, local
  AI triage, Security Onion, MobSF, Nmap, PortSwigger, and GOAD tracks to the
  built-in catalogue with safety and resource guidance.
- **Nuclei scan planner:** the tool catalogue adds an offline, first-party
  command planner for template-scoped Nuclei scans with explicit target and
  template validation, conservative limits, JSONL output, no OAST callbacks,
  no update checks, and authorisation gating. It does not bundle or run Nuclei.
  See `docs/NUCLEI-SCAN-PLANNER.md`.
- **OpenMetadata export bundle:** deterministic publication-safe metadata
  export under `docs/_project_overview/openmetadata/` covering curriculum,
  assessments, competencies, controls, relations, and policy context, with
  explicit privacy guards excluding flags, answer keys, learner records, and
  secrets.
- **Refreshed guest experience:** login, registration, and password recovery
  now share the branded split layout and feature real product screenshots
  rendered from synthetic sample data. Added compact mobile thumbnails, WebP
  brand assets, and refreshed Manual-Lite guest screenshots.

### Changed

- **Lab metadata reconciliation:** registered labs now carry chapter IDs,
  primary competencies, and framework references from the curriculum files,
  and new security events capture request and resource context.
- **Ready-lab content pack:** clarified level conventions, documented quiz
  lengths and canonical tester manifests, converted prose test steps into
  structured checklists, and removed the subnet example from learner content.

### Performance

- Moved the remaining database-only route handlers off the event loop and
  batched student dashboard, instructor overview, and track quiz queries.
- Unblocked report handlers so slow exports no longer hold request workers.

### Fixed

- Surfaced the first-lab flag submission, help, and next-exercise actions in
  the learner workspace, and corrected the first-completion prompt.
- Stabilized OpenMetadata source hashes across Windows and Linux line endings.

## [5.65.102] - 2026-12-28

### Fixed

- **Lab desktop image selection:** extracted `rangeboxImageForLab` and
  `defaultRangeboxImageForLab` into `utils/rangeboxImage.js`. Malware-track labs
  now launch the REMnux desktop, OT labs with `mbpoll`/`snap7` and Metasploit
  labs launch Kali, and every lab's Launch action matches its panel desktop
  label instead of silently launching VPN-only for intermediate labs.
- **Lab tool audit:** `scripts/audit-lab-tools.py` now shell-quotes multi-word
  probe commands (`python3 -c 'import snap7'`, `'import oletools'`), so
  installed Python packages are detected correctly; the full RangeBox image
  reports 0 missing declared tools.
- **Live lab harness:** `scripts/lab_harness.py` passes `/dev/kvm` to
  KVM-preferred/required services like the backend spawn path, defaults
  `LABS_HOST_PATH` for host-side compose bind mounts, waits briefly for labs
  with no declared expected service before solving, and still requires flag
  recovery on stateful repeat solves without re-asserting preconditions
  changed by solve one.
- **Live-memory lab test:** `forensics-3-1-live-linux-memory` uses
  `grep -a` when reading NUL-separated `/proc/*/environ`, so the automated test
  step can read the live flag.

## [5.65.101] - 2026-12-28

### Fixed

- **RangeBox image build:** Kali rolling no longer provides the
  `python3-snap7` apt package, so `RangeBox/Dockerfile` now installs
  `python-snap7` from PyPI in the existing Python tool layer. This restores
  clean builds of `opencyberrange/rangebox:full` with the S7comm client used
  by the OT lab workbook and `scripts/audit-lab-tools.py`.

## [5.65.100] - 2026-12-28

### Fixed

- **Ready-lab simulator bind mounts:** shipped lab compose files now reference
  `${LABS_HOST_PATH}/<track>/<lab>/...` instead of `./containers/...`. The
  backend passes the compose file to Docker from inside the container, so
  relative sources resolved to `/labs/...` on the host; Docker silently
  created root-owned directories there and the simulator failed at startup
  with `IsADirectoryError`. Updated 84 compose files (all 82 ready-lab
  simulators plus `network-2-6-wstunnel-c2-tunneling` and
  `network-12-6-appliance-segment`).
- **Compose bind-mount guard:** `validate_lab_compose()` now rejects relative
  bind sources and volume interpolation other than `${LABS_HOST_PATH}/...`,
  closing host-path injection through backend environment variables. Added
  regression coverage and a test that validates every shipped lab compose file.

### Verified

- **Playwright lab walkthrough:** `detection-1-1-windows-event-triage` and
  `platform-1-1-docker-container-security` passed a real-browser walkthrough on
  development (launch, workspace, embedded workbook, invalid-flag rejection,
  correct-flag completion celebration) with 30/30 checks.

## [5.65.99] - 2026-12-28

### Changed

- **Markdown sanitisation profile:** `renderMarkdown()` and
  `renderLabMarkdown()` now pass an explicit DOMPurify configuration using the
  HTML profile only, forbidding `style`, `form`, `input`, `button`, `textarea`,
  and `select` elements plus inline `style` attributes. Added a regression test
  covering script, event-handler, SVG/MathML, form, and inline-style payloads.
- **Lab isolation audit precision:** `scripts/audit-lab-isolation.py` now
  checks declared `hostnames` and `topology` target fields rather than raw
  `lab.yaml` prose, preventing false positives on synthetic evidence strings;
  regression tests cover the real catalogue and a synthetic management-endpoint
  target.
- **SQL-safety lint robustness:** `scripts/lint_sql_safety.py` reads UTF-8 with
  BOM (`utf-8-sig`), removing false parse errors, and the validated-identifier
  SQL sites carry explicit `# sql-safe` annotations with reasons. The local
  SQL-safety lint now passes cleanly.

## [5.65.98] - 2026-12-28

### Fixed

- **Platform watchdog lock handling:** `scripts/ensure-platform.sh` opened the
  single-run lock descriptor only inside a probe subshell, so the parent's
  `flock -n 9` failed with `Bad file descriptor` and the script logged
  "another run holds the lock; nothing to do" on every timer run. The lock is
  now opened in the current shell, uses a per-UID fallback path, and
  distinguishes lock contention (`flock` exit 1) from real lock errors.
- **Data-integrity review scope:** a recorded review now covers only writes up
  to its recorded window end. New unattributed writes after a review reopen
  the integrity warning and review form, and the review API records the count
  of currently unreviewed writes. The Admin -> System -> Integrity table shows
  how many new writes need a fresh review.
- **Role helper fallback:** `hasRole()` now returns `false` for unknown role
  names instead of treating an unknown required role as student level.

### Security review

- Re-ran the security delta scan, safe-link/URL checks, nginx security-header
  check, CSP hash check, privacy exclusion audit, SQL-safety lint, Bandit
  medium findings review, minor-safe/malware/Windows artifact audits, npm
  audit (0 vulnerabilities), and pip-audit.
- `pip-audit` reports Pillow 13.0.0 `CVE-2026-137940` (ImageMath
  `INT32_MIN / -1` crash) with no fixed release available. OpenCyberRange never
  calls `PIL.ImageMath`; upload validation accepts only PNG/JPEG/WebP and
  re-encodes accepted images to PNG, so the affected mode-I/TIFF path is not
  reachable. Recorded as accepted dependency exception `DEP-01` in
  `docs/TRACKED-EXCEPTIONS.md`.
- `audit-lab-isolation.py`'s single critical hit is the offline simulator lab
  `platform-7-1-calico-network-policy`, where `169.254.169.254` appears only
  as a synthetic policy/evidence marker in `lab.yaml`; its read-only simulator
  container drops all capabilities and does not call the address.

## [5.65.97] - 2026-12-28

### Added

- **Cryptography Bill of Materials (CBOM):** a deterministic CycloneDX 1.6
  CBOM (`platform/backend/app/data/about/sbom/cbom.json`) and generated
  human-readable summary (`docs/CBOM.md`) list algorithms, protocols, key
  material, cryptographic libraries, and post-quantum posture. The About page
  serves it beside the SBOMs, and Quality checks verify both stay current.
- **Ready-labs simulator SBOM:** a CycloneDX 1.6 SBOM for the shared offline
  simulator image (`ready-labs-simulator.cdx.json`), including its Python base
  image digest and source hashes.
- **Release 6.0 rehearsal runbook:** `docs/RELEASE-6.0-REHEARSAL.md` captures the
  entry gates, clean-install, migration, restore-drill, and close-out steps.

### Changed

- **Third-party licence inventory:** updated `THIRD_PARTY_NOTICES.md` and
  `platform/backend/app/data/about/licenses/` for the ready-labs simulator and
  tooling (curl, jq, Python 3, BIND/dig, base images), with new licence texts
  and About inventory entries (41 licence files).
- **Documentation counts refreshed:** active docs now match the 312-lab,
  20-track, 301-workbook, 264-public/47-course/1-draft catalogue and the
  238-rotating/74-static flag split; the documentation map registers
  `docs/CBOM.md` and `docs/RELEASE-6.0-REHEARSAL.md`.
- **Role helpers:** the frontend router now uses the shared `roles.js` helpers
  instead of duplicating the role hierarchy and governance-role list.

### Fixed

- **Targeted lab session extension:** `POST /api/labs/extend` accepts an
  optional `session_id` query parameter and only extends that caller-owned
  running session, avoiding extensions on the wrong session when a learner has
  more than one running. The RangeBox and track views pass the active session
  ID.

## [5.65.96] - 2026-12-28

### Added

- **Recovery-code used notifications:** consuming a single-use MFA recovery
  code now emails the account holder a best-effort security notice with the
  remaining code count and a link to Profile -> Security & privacy to generate
  a new set. The notice is queued for recovery-code login, step-up
  verification, reauthentication, and administrator MFA-reset reauthentication,
  controlled by `notify_recovery_code_used` and
  `mail_template_recovery_code_used_*`, and never includes a code.

### Changed

- **Dependency refresh within supported majors:** FastAPI 0.170.1, Uvicorn
  0.58.0, SQLAlchemy 2.1.10, psycopg 3.3.11, pwdlib 0.4.2, bcrypt 5.1.0,
  python-multipart 0.0.37, pydantic-settings 2.16.4, email-validator 2.4.0,
  PyYAML 6.0.5, APScheduler 3.11.4, PyOTP 2.12.5, webauthn 3.1.0, redis 8.2.1,
  qrcode 8.3.1; dev mkdocs-material 9.8.3 and ruff 0.17.8; docs toolchain pins
  aligned in the wiki-builder image and Quality/docs-publish workflows;
  frontend lockfile refreshed within existing ranges (Vue 3.5.48, vue-router
  5.7.7, axios 1.23.0, DOMPurify 3.5.2, marked 18.4.4, Vite 8.4.6, ESLint
  10.17.0, and plugins). cryptography remains 50.0.2 pending its major wave.
- **Release 6.0 authentication hardening:** recovery-code-used notifications
  complete the authentication-hardening scope; the contract-review dashboard
  documentation now reflects the implemented `/contract-review` workspace.
- **About inventory and documentation:** regenerated `about.json`,
  `build.json`, licence copies, and backend/frontend CycloneDX SBOMs; refreshed
  overview metadata/SBOM counts, lab counts/freshness docs, and the signed
  supply-chain lock; removed the duplicate `.onboarding-docs.zip` archive.

### Fixed

- **FastAPI 0.170 route auditing:** `app/security/route_audit.py` now resolves
  lazy included-router contexts (`effective_route_contexts()`) so route
  protection and object-route manifest checks cover every effective route.
- **Wiki CSP hashes:** regenerated `tools/wiki-gen/csp-script-hashes.txt` for
  mkdocs-material 9.8.3 (14 hashes across 637 pages; 0 inline event handlers).
- **OpenAPI export:** refreshed for the new upload `format: binary` schema
  fields (556 paths / 624 operations).

## [5.65.95] - 2026-12-27

### Added

- **Ready-labs December 2026 pack:** integrated 82 CTF labs across Detection,
  Space/NTN, Identity, Vulnerability Management, Security Operations, Platform
  Engineering, Network Engineering, Cyber-Physical, AI agentic skills, API
  security, and DNS/email integrity. The catalogue now has 312 lab definitions,
  20 tracks, 301 workbook-mapped labs, and 264 public catalogue labs, with
  deterministic offline simulator fixtures, manifests, competency contracts,
  outcomes, workbook pages, and fallback track quizzes for every new track.
- **Guided onboarding highlights:** a dismissible Start here card on the first
  student dashboard and a first-completion evidence card. Both persist dismissal
  server-side and can be re-enabled from Profile.
- **Central notification and highlight preferences:** Profile -> Security &
  privacy now brings email updates, new sign-in alerts, and dashboard
  highlights together with plain-language descriptions, On/Off state, and a
  restore action for hidden tips.
- **Cohort readiness skills:** added OpenCode specialist skills for cohort
  orchestration, lab lifecycle, RangeBox experience, instructor/admin workflows,
  deployment readiness, end-to-end testing, and feedback analysis.
- **Track quiz fallbacks** for the six tracks added by the ready-lab pack
  (41 quiz banks / 227 questions) and refreshed competency review worksheets.

### Fixed

- **RangeBox standalone launch:** standalone RangeBox containers now receive
  OCR_PROXY_CIDR for their 10.50.x.0/24 network, so the backend can reach
  KasmVNC/websockify and launch reaches ready instead of staying at Starting.
- **Accessibility and contrast:** workbook header contrast, track/exercise/
  workbook/profile contrast across light, dark, and high-contrast themes,
  nested-interactive removal on track level headers, and workbook card
  accessible names.
- **Mobile affordances:** compact action buttons and summaries now meet the
  24 px minimum target size on first-login and profile screens.
- **Profile and Career GPS:** direct links keep Career GPS and Portfolio tabs,
  Career GPS shows strengths and growth areas first and splits charts, atlas,
  and credentials into sub-tabs, and consent-gated errors link directly to
  Privacy & consent.
- **Documentation and review records:** refreshed generated wiki registry,
  documentation map, review worksheets, and quiz bank counts.

## [5.65.94] - 2026-12-26

### Added

- **Instructor cohort overview:** the course Analytics tab now opens with an
  additive cohort card showing the enrolled → started → completed funnel and
  largest drop-off, weakest competency areas with evidence qualifiers, and
  technical failures separated from learning friction. It uses the existing
  analytics endpoints, omits suppressed rows, and adds no new dependency.
- **Quiz and certification expansion:** added Identity and Metasploit track
  fallback quizzes, lab-specific quizzes for the newest Space, Web, Identity,
  and Windows labs, and expanded both practice certification pathways to 12
  questions each (35 quiz banks / 203 questions; 11 certification pathways /
  188 questions).

### Changed

- **Ready-lab content pack polish:** repaired mojibake in the 2027 packs, added
  missing evidence/assessment fields to 55 labs, normalized Track/Level
  metadata, and reconciled quiz and certification counts in the manual and docs.
- **Production deploy hardening:** `deploy-inplace.sh` now force-recreates the
  backend and frontend and fails if the running frontend is not the rebuilt
  `ocr-frontend:latest` image, fixing the repeated stale-frontend deploy issue.

## [5.65.93] - 2026-12-26

### Added

- **Ready-labs content pack:** `content-packs/ready-labs-2026-12/` contains
  CTF-format content for 82 ready-to-build labs — detection engineering (7),
  non-terrestrial Space/NTN (7), 2027 tracks IAM/VM/SOC/Platform/Network
  Engineering (42), cyber-physical CTF pack (3), AI agentic skills (10), API
  security (10), and DNS/email integrity (3) — plus student, instructor, and
  administrator success requirements and lab-to-recognition alignment.
- **Recognition expansion:** `achievements.yaml` gains 15 planned/manual
  entries for detection, space, cyber-physical, evidence, teaching, platform
  stewardship, accessibility, privacy, release, and community-connected
  learning (49 catalogue entries total).
- **Certification practice expansion:** two original 6-question practice
  pathways, Detection Engineering Practice and Space Systems Security Practice,
  bring the shared bank to 11 pathways and 176 questions.

### Changed

- Reconciled active manual and documentation counts for the expanded shared
  certification question bank.

## [5.65.92] - 2026-12-26

### Fixed

- **Host timer refresh:** `deploy/systemd/install-platform-units.sh` and
  `deploy/systemd/install-db-integrity.sh` now restart an already-active
  timer instead of leaving `systemctl enable --now` on the previous schedule,
  so a changed `OnCalendar` replaces an elapsed `OnBootSec` timer immediately.
- **Database-integrity check readability:** the installer sets
  `/etc/opencyberrange` to `0755` (the env file with the signing key stays
  `0600`, the state file is `0644`) and `scripts/db-integrity-check.sh` leaves
  `/var/lib/ocr-integrity` at `0755`, so the deploy-user
  `check-db-integrity-host.sh` and `post-install-check.sh` can verify the
  daily timer state and evidence instead of reporting them missing.

## [5.65.91] - 2026-12-25

### Changed

- **Learner and instructor error guidance:** `apiErrors.js` now maps HTTP status
  codes, validation details, session expiry, permission failures, and network
  failures to actionable next-step guidance; Admin user transfer uses the shared
  parser. TrackDetail and InstructorPanel error handlers and empty states now
  point to the next action, and their competing primary buttons were reduced to
  one per workflow.
- **Peer Manager hardening:** `setup-range-server.sh` now creates a dedicated
  `ocr-peer` system user, runs the unit with minimal `CAP_NET_ADMIN` and
  `CAP_NET_RAW` capabilities, and gives group access only to the WireGuard
  config directory and config (`660 root:ocr-peer`), with matching secret-hygiene
  validation. Needs a host rollout test before being marked verified.
- **Analytics privacy register:** RB-05 is closed; both `pulse-comments` and
  `survey_responses` filter under-18 learners before suppression and the
  existing regression tests pass.
- **Live harness evidence:** `linux-1-1-ssh-service-detection` and
  `network-0-2-dns-basics` each passed a live one-run harness execution on
  development (health, network isolation, flag, and resource checks).
- **Competition evaluation package:** added `competition/` with a judge-facing
  map, seven-lab learning-outcomes evidence matrix, demo guide, testing
  summary, accessibility and security references, known limitations, licence
  and attribution, and submission checklist.
- **Documentation accuracy:** reconciled active pages with the 5.65.90 release
  and catalogue: 230 lab definitions, 219 workbook-mapped labs, 14 tracks, 182
  public catalogue labs, 74 static-flag labs, and current competency-contract
  coverage; refreshed the overview product identity and API contract; updated
  the deployment runbook fallback tag and marked the 2.6.0 workspace review as
  historical.

### Fixed

- **Post-install prebuild check:** `scripts/verify-upgrade.sh` now treats
  `prebuild-labs.sh --dry-run` reporting "No labs found to build" as a pass
  when every lab image is current, instead of failing the check.

## [5.65.90] - 2026-12-25

### Changed

- **RangeBox theme tokens:** the RangeBox toolbar, clipboard panel, lab dock,
  flag form, overlays, and controls now use the shared theme CSS variables
  instead of hardcoded colours, so light and high-contrast themes render
  consistently. Added a source-guard test for the theme tokens.
- **RangeBox responsiveness:** a parent-confirmed ready desktop now skips the
  two-second startup delay, and viewport resize scaling is debounced so the
  desktop no longer jumps while a window is dragged.
- **Route loading state:** lazy route views render a theme-aware
  `RouteLoading` fallback while resolving instead of a blank area.
- **Post-install health check:** `scripts/verify-upgrade.sh` probes the backend
  health endpoint with the runtime's Python `urllib` instead of `curl` (which
  the backend image does not ship), and reports buildable-vs-shared lab counts
  without a false warning.
- **Release publication:** a `Publish release` workflow now verifies the signed
  tag, version agreement, supply-chain lock, and runtime integrity manifest,
  then publishes the GitHub Release from the matching `CHANGELOG.md` section
  with install, upgrade, known-issue, and rollback links.
- **Documentation:** corrected the published lab counts in the README,
  documentation index, and student guide to match `docs/COUNTS.md`, and added
  instructor and operations entry points to the README documentation table.

## [5.65.89] - 2026-12-24

### Fixed

- **Cold-boot watchdog recovery:** `ocr-platform-watchdog.timer` now uses a
  calendar schedule (`*:0/2`) with persistent catch-up instead of
  `OnBootSec`/`OnUnitActiveSec`, which left the timer `active (elapsed)` with no
  next run after the 24 December power outage. The watchdog service is no longer
  ordered behind `docker.service`; `ensure-platform.sh` waits for dockerd itself.
- **Deployment monitor boot ordering:** `ocr-monitor.timer` now runs on
  `*:0/5` with persistent catch-up, and `ocr-monitor.service` checks after
  `ocr-platform.service`, avoiding a false failure alert while the stack starts.
- **Peer Manager boot ordering:** `ocr-peer-manager.service` now waits for
  `docker.service` because it binds the Docker bridge address `172.17.0.1`,
  stopping the cold-boot retry loop (37 restarts on development).
- Added `tests/test_host_boot_units.py` guarding the host-unit schedules and
  ordering, and refreshed the signed supply-chain lock.

## [5.65.88] - 2026-12-23

### Added

- **ARTEX-reference labs:** six new labs with attack and defence coverage:
  `web-3-4-postgres-injection-to-rce`, `web-3-5-webshell-upload-filter-bypass`,
  `web-11-12-kubelet-anonymous-api`,
  `identity-2-2-managed-identity-to-runcommand`,
  `identity-2-3-entra-app-secrets-pim`, and
  `windows-11-10-host-evasion-detection`, plus
  `docs/ARTEX-DETECTION-COVERAGE.md`.

### Changed

- **Evidence notebook coverage:** all 230 labs are classified for the evidence
  notebook: 58 opt-in labs (including eight existing labs moved to opt-in) and
  172 reviewed opt-outs in `evidence-notebook-opt-outs.yaml`, with the
  `audit-evidence-notebook-coverage.py` gate and
  `docs/EVIDENCE-NOTEBOOK-COVERAGE.md`.
- **Career GPS v1.2:** navigation contract adds evidence tiers and freshness
  bands and `GET /api/navigation/constellation`; the learner profile adds an
  opt-in, lazily loaded 3D SVG constellation with keyboard, reduced-motion, and
  list alternatives. Cyber DNA v3 competency scores now include evidence tier
  and freshness.
- Regenerated competency contracts, lab outcomes, NICE mappings, OpenAPI/API
  manual, counts, workbook docs, documentation register, and supply-chain lock.

## [5.65.87] - 2026-12-22

### Changed

- **Manual screenshots and consistency pass:** refreshed the Career GPS and
  admin modal figures (edit exercise, compose, create exercise, Disk
  Management) from the development host; updated Admin navigation wording and
  routes (`Exercise library`, `Platform settings`, `System health`), Platform
  settings category/save-button copy, instructor import/create steps, and the
  Career GPS fading-signal caption.

## [5.65.86] - 2026-12-22

### Fixed

- **Admin modal bindings:** `Admin.vue` passed inline assignments such as
  `v-modal-dialog="showDiskModal = false"` to the modal directive, which
  evaluated during render and reset the `v-if` before the dialog could stay
  open. The modal directives now receive named close-handler references, so
  Create/Edit Track and Level, Disk Management, Create/Edit Exercise, and
  Launch As dialogs render and close normally. Added a source guard test that
  rejects non-reference `v-modal-dialog` bindings.
- **Manual screenshot tooling:** added targeted `career-gps` and `admin-modals`
  captures plus TOTP admin login support, and refreshed the two Career GPS
  figures from the consenting synthetic demo account.

## [5.65.85] - 2026-12-22

### Changed

- **Confirmation and prompt migration (frontend P0):** replaced all remaining
  native `window.confirm()` and `window.prompt()` calls with the shared
  `useConfirm()` service and `ConfirmHost`/`ConfirmDialog`. Confirmations now
  name the object, use danger styling for destructive actions, and keep the
  modal focus/Escape behaviour; prompts have labelled inputs with minimum-length
  validation and resolve `null` on cancel. Export-reason prompts are awaited
  through the same dialog. Added service/host/prompt regression tests.

## [5.65.84] - 2026-12-22

### Changed

- **Modal accessibility (frontend P0):** `v-modal-dialog` now supports a
  `[data-autofocus]` initial target and ignores hidden/inert controls. The
  confirmation, command palette, orientation tour, re-authentication, and pulse
  survey dialogs use it for initial focus, Tab/Shift+Tab trapping, Escape
  closure, and focus restoration. The orientation tour no longer advances from
  a global Enter keypress, and dialogue focus/restore behaviour has component
  regression tests.
- **Keyboard controls:** the instructor invite-code copy chip, removable course
  pills, and Diagnostic Log heading are native buttons with visible focus and
  accessible labels; the i18n and accessibility baselines were lowered.

## [5.65.83] - 2026-12-22

### Fixed

- **Course scoreboard privacy:** `GET /api/courses/{id}/scoreboard` is now
  course-staff only (owner, admins, assigned course staff); learner dashboards
  no longer compute or display `scoreboard_rank`, and the dead learner
  scoreboard markup in `Course.vue` was removed. The course achievements
  listing is likewise course-staff only.
- **Broken links:** CommandPalette Evidence notebook now opens `/my-evidence`;
  removed the dead `/studio` navigation buttons from the instructor panel.
- **Copy truthfulness:** Discover no longer calls long exercises "short" or
  claims instructors see only aggregates; Impact explains provisional points
  accurately.
- **Accessibility:** workbook cards are keyboard-operable with role/label and
  Enter/Space handlers; ChangePassword visibility buttons have accessible names
  and pressed state.

## [5.65.82] - 2026-12-22

### Changed

- **Event-loop responsiveness (P5):** RangeBox standalone launch and VNC
  relay Docker probes now run in worker threads; ZIP/backup/report upload
  handlers run synchronously in the threadpool and read the spooled file
  directly, keeping archive parsing and disk writes off the event loop.
- **Public endpoint protection (S1):** per-IP rate limits added to Open Badges,
  public config/community events, the public competition view, and shared
  portfolio token reads.
- **WebSocket authentication (S2):** VNC relays accept single-use WebSocket
  tickets only (no raw JWT query-string fallback) and re-check that the
  account is active, approved, and unlocked.
- **Access-token lifetime (S3):** `JWT_EXPIRATION_HOURS` default reduced from
  24 to 1 across config, `.env.example`, and both Compose files; docs updated.

## [5.65.81] - 2026-12-22

### Changed

- **Event-loop responsiveness (P1):** converted 370 no-await `async def` route
  handlers across 42 files to sync `def` handlers so FastAPI runs their
  database-only work in the threadpool instead of on the event loop. Handlers
  that are awaited by other endpoints (course overview/exercises, VPN config)
  remain async; direct-call tests updated for the sync contract.

## [5.65.80] - 2026-12-22

### Changed

- **Event-loop responsiveness (P2):** moved Argon2 password hashing and
  verification off the uvicorn event loop for login, registration, password
  reset/change, MFA disable, self-service account deletion, admin user
  creation/reset, reauthentication, production cutover, and first-run setup.
  Login, delete-account, MFA disable, reauthenticate, and production-cutover
  handlers now run as sync FastAPI handlers in the threadpool; the async
  handlers that still await other work hash via `run_in_threadpool`.
- Added `set_user_password_hash()` so precomputed hashes use the same rehash
  stamp and security-version bump as `set_user_password()`.

## [5.65.79] - 2026-12-22

### Added

- **Generated route-protection gate:**
  `platform/backend/tests/test_route_protection.py` audits every OpenAPI
  `/api` operation against runtime authentication/permission dependencies and
  the reviewed public-route allowlist
  (`platform/backend/app/security/public_routes.json`, 41 routes). It also fails
  on stale allowlist entries and OpenAPI/runtime route drift.

### Changed

- **Alembic schema consolidation:** legacy inline startup schema changes moved
  from `app/main.py` into migration `0083_inline_schema_parity`, which is
  catalog-checked and idempotent. Startup now runs Alembic immediately after
  `create_all` under the schema advisory lock (stamping the legacy `0082`
  baseline and upgrading to head when no revision row exists) and fails closed
  in production if migration fails. No inline `ALTER TABLE` statements remain
  in `main.py`.

## [5.65.78] - 2026-12-22

### Changed

- **User and admin manual refresh:** brought the manual to the current release,
  added the External learning and outside credentials page, updated Career
  Atlas, knowledge-check, admin, disk-management, platform-settings, and edition
  pages, and refreshed the live screenshot set with Privacy Mode and synthetic
  demo accounts.
- **Documentation cleanup:** corrected stale counts and stack references,
  replaced live addresses, account names, and training passwords with
  placeholders, retired the stale 5.30 status snapshot to the archive, and
  removed the unused project overview zip.
- **Onboarding documentation:** refreshed `.onboarding-docs` for PostgreSQL 17,
  current routes and views, external credentials, quiz coverage, deployment and
  release checks, and quality gates, and added links to the workspace MVP plan
  and documentation backlog.
- **Planning and review records:** added the Student Lab Workspace MVP plan,
  the all-pages skill review and recommendations, and the persistent
  documentation update backlog.

## [5.65.77] - 2026-12-21

### Added

- **Space track knowledge check:** added `platform/labs/Space/_track_quiz.yaml`
  with five original telemetry and command-security benchmark questions, so
  `ntn-1-1-bus-telemetry-and-commands` now has a fallback knowledge check like
  the other tracks.

### Fixed

- **Question-bank documentation:** corrected the shared certification bank
  count to 164 items across nine pathways, the OWASP LLM Application count to
  26, and the lab/track quiz coverage to 26 banks and 158 questions.
- **Achievement wording:** replaced age-coded "Grade 10-12" and "beginning cyber
  foundations" copy for the Beginning Cybersecurity explorer and Digital
  Frontier collection with current track vocabulary.

## [5.65.76] - 2026-12-21

### Fixed

- **Admin provisional NICE review queue:** the Open button now opens a lab by id
  even when the cached lab list does not contain a draft/unlisted lab (such as
  Orbital Relay). Unmapped queue rows no longer show a `Mark reviewed` action
  that would return 400; they show "Seed a mapping first" instead.
- **Disk Management:** added a Disk Management button on the System tab and a
  Host disk card showing total/used/free/percent. Image pruning now removes
  older `pre-*` rollback tags while keeping the newest rollback per repository,
  alongside dangling and superseded digest tags.
- **Log hygiene:** OCR containers now use bounded `json-file` logging
  (`max-size=10m`, `max-file=3`) on production and development.

## [5.65.75] - 2026-12-21

### Fixed

- `DELETE /api/profile/external-credentials/{id}` now returns a bodyless 204
  response, removing the uvicorn `Response content longer than Content-Length`
  ASGI error after a successful delete.
- Added frontend tests for the external-credentials panel and Career Atlas
  opportunities; corrected two workbook links to the in-workbook free-training
  register.

## [5.65.74] - 2026-12-21

### Fixed

- Removed the profile menu link's redundant `aria-label` so its accessible
  name matches the visible user identity text; clears the remaining UI smoke
  `label-content-name-mismatch` finding.

## [5.65.73] - 2026-12-21

### Fixed

- Added `ExternalCredential` to the models package `__all__` export so the
  backend ruff lint gate passes on the release tree.

## [5.65.72] - 2026-12-21

### Added

- **External learning opportunities for the Career Atlas.** Added
  `platform/backend/app/data/learning-opportunities.yaml` with curated
  link-only resources (Centri mental health and free courses, PortSwigger Web
  Security Academy, CyberStart Canada, Great Learning Academy, Dark Reading,
  SWOCTS resources, and career references) mapped to career families, track
  slugs, competency ids, and Beginning Cybersecurity starter-lab reference
  ideas. Career Atlas family details now include the mapped opportunities and
  proposed starter-lab ideas.
- **Learner-supplied external credentials.** Added `external_credentials`
  (migration `0082_external_credentials`) with learner CRUD endpoints,
  self-reported labelling, URL/date validation, account-export and erasure
  coverage, and tenant RLS. Credentials map to Career Atlas families (bounded
  supporting points) and Career GPS navigation/direction (bounded partial
  credit and fit boost), never counting as verified platform evidence.
- **Profile -> Career GPS panel** for recording external credentials and
  browsing opportunities by subject.

### Fixed

- Production OIDC discovery: documented `OIDC_EXTRA_HOST` for split-horizon
  issuer resolution and added it to the compose override (production live
  backend now resolves its internal reverse proxy).
- Scheduled UI smoke expected the old profile tab count; it now accepts the
  current gated tab range and the profile/login/events/RangeBox accessibility
  findings were fixed.
- Removed dead Kaggle dataset links from the OT ICS PCAP guide and made the
  external-link checker retry transient timeouts as warnings instead of hard
  failures.
- `ntn-1-1` now serves its flag from the unauthenticated command response and
  its release-proof test expects `OCR{`; `lab-release-proof.py` has 0 failures.

## [5.65.12] - 2026-12-06

### Security

- **Lab compose validation is an allowlist.** `validate_lab_compose` now rejects
  unknown top-level and service keys, host-backed named volumes
  (`driver_opts`/`device`), `security_opt` other than `no-new-privileges`,
  unapproved `sysctls`, host namespace sharing (`pid`, `ipc`, `uts`, `cgroup`,
  `userns_mode`), absolute `env_file`/Dockerfile paths, and build contexts that
  resolve outside the lab tree. Uploads run the same validator and fail instead
  of only warning.
- **SSO email linking no longer leaves a second way in.** Linking an existing
  local account by verified email disables local password login, rotates the
  password hash, bumps `security_version`, and revokes every session and refresh
  family.
- **Lab egress no longer emits lab-to-lab ACCEPTs.** The `DOCKER-USER` policy
  keeps only the shared-target allows, and `harden-lab-egress.sh` removes rules
  left by older releases and its audit fails on cross-lab ACCEPTs and duplicate
  rules.
- **RangeBox KasmVNC port 6080 is restricted to the proxy range.** The
  entrypoint allows loopback and `OCR_PROXY_CIDR` and drops every other source.

### Content

- Replaced the copied defensive-takeaway text in 16 Web labs with guidance
  specific to each vulnerability.
- Delayed and rewrote the late hints that handed over a working payload or
  exact path in `web-1-7`, `web-1-8`, `web-2-1`, `web-2-2`, `web-2-3`, and
  `web-2-5`.
- Extended the SQL injection quiz bank from 6 to 14 questions, adding
  remediation, detection, business-impact, and secure-development coverage.

### Documentation

- Added the fr-CA terminology glossary as the Quebec French authority for UI,
  email, and legal wording.
- Added the RangeBox series review and the Web labs content review.

## [5.65.11] - 2026-12-06

### Fixed

- **An unmounted container no longer reports its container ID as the instance
  name.** The instance identity falls back to `/host/hostname`, then
  `/etc/hostname`, then the socket host name. Inside a container without an
  explicit host name those values are the 12-character container ID, so the dev
  instance card displayed `e3f37256047c`. Every candidate is now rejected when
  it looks like a container ID; the host shows "Not recorded" and prompts the
  operator instead of inventing a name. Set `OCR_INSTANCE_NODE` or record the
  identity file on such a host.

## [5.65.10] - 2026-12-06

### Fixed

- **A reboot can no longer leave the platform down.** On 6 December the
  production host booted, containerd exceeded systemd's default start timeout,
  and `docker.service` failed. Units with `Requires=docker.service`
  dependency-failed with it, so `ocr-platform.service` never ran even though
  Docker recovered moments later. `restart: unless-stopped` cannot help when
  the containers do not exist. New `deploy/systemd/ocr-platform.service` and
  `ocr-platform-watchdog.timer` wait for the daemon and reconcile the stack
  every two minutes; `containerd-timeout.conf` raises the start timeout, and
  `scripts/ensure-platform.sh` is idempotent and never touches volumes.

### Added

- **The admin UI now says which instance is serving traffic.** A local
  deployment identity (`/etc/ocr-ha/identity.json`) works without the optional
  HA collector. Admins get an always-visible instance card in
  **Admin → System → Health** and a red failover banner on every page when a
  host is recorded as serving in place of the primary. `scripts/record-instance-identity.sh`
  records or clears the identity; `GET /api/admin/system/identity` exposes it.
- `scripts/monitor-deployment.sh` reports the instance identity and can raise a
  failover alert with `EXPECT_PRIMARY=1`, so off-screen monitoring catches a
  promotion the UI already shows at the screen.

## [5.65.9] - 2026-12-05

### Fixed

- **The About page called PostgreSQL 17 a planned upgrade.** 5.65.4 moved the
  compose pin to 17, but the platform health row still hardcoded the 17 upgrade
  and `versions.yaml` still recorded 15. The row now derives its status from the
  live major version, and the recorded runtime matches the image.

## [5.65.8] - 2026-12-05

### Fixed

- **The RangeBox sandbox warning no longer covers every lab.** Firefox showed a
  non-dismissible "The security sandbox is disabled" bar because the image
  disables the content sandbox (`MOZ_DISABLE_CONTENT_SANDBOX=1`), and Docker's
  seccomp profile blocks the user namespaces the sandbox needs. The image now
  seeds a Firefox profile with `user.js` and `chrome/userChrome.css` that hide
  the sandbox infobars and the telemetry prompt. The trade-off is unchanged and
  documented in `RangeBox/SECURITY-MODEL.md`.
- **A stale lab network no longer blocks a deploy.** `deploy-inplace.sh` counted
  every `lab_*` network, including the six left behind by error sessions with no
  container attached. It now counts a network only when it still has a running
  container. This is what refused `v5.65.7`.

### Added

- `docs/CATALOGUE-COVERAGE.md` maps the 223 labs to the ten critical
  infrastructure sectors and NIST CSF 2.0 functions, names the gaps, and lists
  twelve labs that would close the most important ones.

### Changed

- `v5.65.7` was tagged but never deployed; `v5.65.8` supersedes it and carries
  the wiki-builder rebuild and Markdown sanitizer.

## [5.63.14] - 2026-11-30

### Fixed

- **A tab left open across a deploy no longer breaks every route.** Vite gives
  each lazy route chunk a content hash, and a new frontend image replaces the
  old files. A tab still running the previous entry bundle therefore asked for
  `/assets/TrackDetail-B1ryCQHs.js` and `/assets/DashboardRouter-BVSXd6-X.js`
  after the `5.63.13` deploy, received `404`, and made the Cyber DNA first-run
  page look like it had no working buttons. The app now listens for Vite
  `preloadError` and router chunk-load failures and reloads once, with a
  60-second guard, so the tab picks up the current build. This affected any tab
  open before a deploy, not only new learners.

## [5.63.13] - 2026-11-30

### Fixed

- **Session flags no longer disappear in `flag_mode: replace` labs.** Docker
  Compose was interpolating `$LAB_FLAG` while parsing the generated override, so
  the command became `s#OCR{…}##g` and erased the flag. The override now escapes
  it as `$$LAB_FLAG`, and the container shell writes the real session flag.
  This affected 17 labs, including the DNS TXT note in
  `network-0-2-dns-basics`. A regression test covers the replace path.
- **Career Atlas “Open path”** now scrolls to and focuses the opened family
  detail. Before, it selected the family far below the fold, so the button
  looked inert.
- **Beginning level names** are now age-neutral: RangeBox Foundations, Command
  Line Files and Networks, Defensive Evidence, Applied Challenges
  (migration `0080_beginning_level_names`).

### Added

- **Quick problem options** in the exercise issue form: **No flag found**,
  **Flag rejected**, **Target unreachable**, and **Workbook problem**. Selecting
  one sets the category and a useful message, so a learner can report in one
  click.
- **Future lab plan** for DMARC, DKIM, and DNSSEC after the DNS basics labs:
  `docs/FUTURE-LABS-DNS-EMAIL.md`.

## [5.63.12] - 2026-11-30

### Changed

- **Beginning Cybersecurity replaces High School.** The learner-facing track is
  `beginning-cybersecurity`, "Beginning Cybersecurity", with levels 1-4 instead
  of grades 9-12. The 18 labs, workbook chapters, tester manifests, competency
  contracts, and workbook paths were renamed together. Migration
  `0079_beginning_cybersecurity` keeps existing rows and completion history.
- **Age-inclusive copy.** The pathway now uses learner/instructor language, with
  no school, grade, teacher, classmate, or trusted-adult framing. A new
  `scripts/check-age-inclusive.py` gate runs in Quality.
- **Skill and difficulty progression.** Each exercise depends on the one before
  it; the first exercise of each level depends on the previous level. The log
  review, challenge, defensive-evidence, and applied levels are `intermediate`.
  `tests/test_beginning_pathway.py` enforces the chain.
- **Flagship is defined.** Flagship means one of the five anchor roles with the
  deepest curriculum coverage, not a ranking. The readiness panel, role
  switcher, Career Atlas page, and glossary say so.
- **Capstone Builder** uses the platform surface tokens and one divided plan
  body instead of white fallback panels and stacked boxes.
- **Privacy notices** have a fixed **Close** control.

### Verified

- 823 backend tests passed; frontend 119 passed and the build succeeds.
- Competency audit: 0 competency-id or weight changes across the 18 renamed
  labs; 4 difficulty labels changed to `intermediate` for the progression.
- DNA and GPS inputs are unchanged; existing completions keep their stored
  mapping snapshots.

## [5.63.11] - 2026-11-30

### Fixed

- **DFIR evidence no longer comes from general reconnaissance.** The
  Investigator branch and DFIR affinity now require OSINT, forensics, malware, or
  network-analysis work. Linux discovery and connectivity labs count for
  Explorer, Builder, and the defensive view only. Cyber DNA formula `2026.15`.
- **Career alignment follows completed labs.** The profile card uses the tracks
  (then specific categories) of completed labs and states the count it used. It
  no longer uses the highest generic DNA class, which gave every active learner
  the Builder/AppSec roadmap. With no mapped lab it shows no path.
- **Career Atlas requires domain evidence.** A family scores only from completed
  labs in its own tracks or categories. Generic branch scores cannot unlock
  OSINT, AppSec, cloud, identity, OT, AI, or GRC. Atlas version `2026.2`.
- **Old-only practice is not counted as recent.** The affinity counters always
  carry explicit zeroes, so a learner with only older work sees "no practice in
  the last year" instead of a false recent count.
- **Accepted submissions increase the evidence portfolio.** Grading a lab
  submission creates an evidence record; a score at or above 70 is accepted
  immediately, and accepted workbook/submission evidence is counted per
  competency axis. A failed adapter cannot undo the grade.

### Changed

- The profile's Career alignment card hides the certification roadmap when no
  completed lab supports a path.
- **Capstone Builder visual treatment.** The instructor view now uses the
  platform surface tokens instead of white fallback panels, and the five plan
  sections share one divided surface rather than five separate boxes. The gate,
  metrics, tables, chips, and action footer follow the same hierarchy in dark,
  light, and high-contrast themes.
- **Privacy notice close control.** The full notice and the youth summary have a
  fixed **Close** button: it closes the tab when the browser allows it, and
  otherwise returns to the previous page or the platform home.

## [5.63.10] - 2026-11-30

### Fixed

- **Support claim conflict.** A ticket already claimed by another admin now
  returns `409` instead of letting a second admin silently take it; the holder
  can still re-claim.
- **Tool metadata syncs on deploy.** `app.scripts.sync_lab_tools` updates only
  `labs.tools` from `lab.yaml` and the central requirement file, and the deploy
  runs it after the backend is healthy. A central change no longer needs a full
  `discover_labs` or a manual step.
- **Prebuilds are serialised.** The lock moved into `prebuild-labs.sh`, so a
  manual `--all` and a deploy-started `--changed` cannot race the same image
  tags. The deploy relies on that lock instead of wrapping the call.

### Changed

- Exercise quiz results use the served question key, matching the key the
  learner answered.

## [5.63.9] - 2026-11-30

### Added

- **Stuck? Ask for help** in the exercise workspace. It files a journey ticket
  (`SUP-000123`) with the lab, step, message, and contact, emails the operator,
  and appears in **Admin → Support**. Claim before working it, resolve with a
  note. Flags are redacted before storage.
- **Journey tickets** share the ticket contract (key, type, priority,
  `open → claimed → resolved`, assignment, journey stage) with the campaign
  tickets, so later journey work reuses the same queue. Migration `0078`.
- **Pilot 2 metrics report.** `scripts/pilot-metrics.py` prints the funnel for
  exercise one (registrations, launches, first flags, completions, under-15
  completions, return, surveys, issues, support tickets) and the fresh-eyes gate
  from the verification ledger.

## [5.63.8] - 2026-11-30

### Added

- **Tool requirements for 83 more labs.** The Windows and Linux tracks now
  declare the tools their workbooks actually use, derived from the commands in
  each page. Coverage rises from 71 to **154 of 223 labs**.
- The requirements live in `platform/backend/app/data/lab-tools.yaml`, not in
  `lab.yaml`. The signed `lab_hash` covers `lab.yaml`, so a metadata backfill
  there would invalidate every competency review on the edited labs. A lab's
  own `tools:` still wins; the file is the fallback.
- **CI ratchet:** a new lab with no tools in either place fails
  `audit-lab-tools.py --check-metadata`. The 69 labs still without metadata are
  recorded in `docs/lab-tools-baseline.txt` and retire one batch at a time.

## [5.63.7] - 2026-11-30

### Fixed

- **The evidence notebook has a way out.** The page opened from the exercise
  workspace had no back or close control. It now has **Back to exercise**, and
  Escape returns to the workspace.
- **The default desktop now has the tools the labs declare.** `msfconsole` was
  missing from the default `rangebox:lite` image, so all eight Metasploit labs
  opened a desktop without Metasploit. The default is now
  `opencyberrange/rangebox:full` (Kali + Metasploit); `lite` remains available
  for constrained hosts.
- The shared desktop image gained `mbpoll` (OT Modbus), `default-jre-headless`
  (Karate), `clamav` (malware triage), `exiv2` (EXIF), `ghidra` (static
  reversing), `python3-snap7` (S7comm), and `oletools` (malicious documents).

### Added

- `scripts/audit-lab-tools.py` inventories every lab's declared tools, reports
  per-track coverage, and checks an image for missing binaries.
  `docs/LAB-TOOL-AUDIT.md` records the findings: 71 of 223 labs declare tools,
  and the metadata backfill is the next content task.

## [5.63.6] - 2026-11-30

### Fixed

- **Backend restart after a busy period.** The metrics sampler counted active
  sessions and then called the Docker API while its database transaction was
  still open. On a busy host that left the connection `idle in transaction`,
  holding an `ACCESS SHARE` lock on `lab_sessions`. The next backend start
  could not drop and recreate the integrity triggers: the exclusive lock waited
  thirty seconds, the startup step failed closed, and every API call returned
  502 until the leaked session was cleared. The sampler now ends its read
  transaction before touching Docker.
- **Expired-session cleanup** now reads the expired and stale session ids,
  closes the session, performs the Docker teardown, and updates each row in a
  short transaction. It no longer holds row locks across container removal.
- Connections now set `idle_in_transaction_session_timeout` (default 120 s) as
  a backstop, so no future code path can pin locks indefinitely. Override with
  `DB_IDLE_TX_TIMEOUT_MS`.

## [5.63.5] - 2026-11-30

### Fixed

- **A correct flag is never refused.** The launcher seeds a per-session flag
  only when the learner can actually obtain it. It now inspects the lab's build
  context first: if the static value survives in a banner, a generated log, a
  pcap, a split flag, or anywhere other than the rotation point, the lab grades
  the static value instead. `scripts/audit-flag-rotation.py` reports the 18
  labs whose artifacts still need session-aware rendering; the runtime falls
  back safely for all of them.
- **Topology node flags rotate.** `OCR_FLAG` is injected by the topology engine,
  not the compose environment, so it previously kept the static value while the
  session graded a different one.
- **The framed workbook renders styled.** The iframe was an opaque origin, so
  its CSS, scripts, and images were third-party requests and the wiki cookie
  was withheld; every asset redirected to `/login`. `allow-same-origin` restores
  the cookie. The separate wiki origin remains the long-term isolation fix.
- **Quiz answers are no longer always first.** Exercise checks, level quizzes,
  and the threat-map round shuffle options per learner and grade against the
  authored index. Practice sessions already did.
- **Deploys refresh changed lab images.** Lab images are built from the
  repository and persist across releases, so a lab code change kept running the
  previous image. `deploy-inplace.sh` now runs `prebuild-labs.sh --changed` in
  the background after a deploy (`--skip-labs` opts out).
- Desktop images disable xfce4-terminal's unsafe-paste dialog; pasting a
  workbook command is the intended workflow. Fixed double-encoded bullets in
  the exercise header.

### Added

- **Unified question bank with human review.** Administration → Question banks
  → All questions reads every certification, lab, track, and level question,
  shows every option and the correct answer, and records a review against the
  question's content hash. Editing a question returns it to unreviewed; a
  malformed bank is reported rather than hidden. Migration `0077`.
- **Human verification ledger.** `docs/human-verification.yaml` records each
  real run; `scripts/human-verification.py` tallies coverage, defects, and the
  Pilot 2 fresh-eyes gate.

## [5.63.4] - 2026-11-30

### Fixed

- **Course staff assignment.** The person list only offered accounts whose
  global role was already instructor, mentor, or teaching assistant, so a
  student could never be selected as a mentor or TA. The list now offers the
  institution's active accounts (minus the course owner and anyone already
  assigned); the chosen course role is what makes them staff.

## [5.63.3] - 2026-11-30

### Fixed

- **Rate limits behind the proxy.** Every request arrived from the deployment
  proxy, so login, spawn, and anonymous limits shared one bucket for all
  learners. `OCR_TRUSTED_PROXIES` names the proxy; its `X-Forwarded-For` now
  supplies the client address, and only a trusted peer may set it. This also
  makes per-client abuse visible in the application logs.

## [5.63.2] - 2026-11-29

### Added

- **Report an issue** in the exercise workspace: category, what happened, and an
  optional anonymous report, sent from the point of failure with the lab and
  step. Reports are staff-readable by institution and can be marked
  acknowledged, fixed, or closed. This is the first input for Quality
  Contributor recognition.

### Fixed

- Contract review forms now sign the contract the platform serves; a stale draft
  could previously seed the competency rows and reproduce a mismatch after
  reload.

## [5.63.1] - 2026-11-29

### Fixed

- `deploy-inplace.sh` fetches tags before selecting or verifying the release, so
  a freshly pushed tag is not reported as unsigned. It also refuses to recreate
  the platform while lab sessions are active unless `--force` is passed, and
  auto-selection ignores prerelease tags. Prerelease filtering in
  `deploy-updates.sh` already handled this.

## [5.63.0] - 2026-11-29

### Added

- **Connected campaigns (7.2/7.3):** campaign instances, accepted artifacts,
  persistent entity state, unresolved questions, a ticket board with capacity,
  WIP limits and competency gates, and unlock reasons that name what is missing.
- **Campaign view:** stages, reachable and locked labs with the missing
  condition, capacity, and ticket actions.
- **6.5 UI:** per-course data contract and learner consent, including publishing
  a new version; the evidence page exports a portfolio for a granted purpose and
  says `signed: false` until an instructor signature is attached.
- **Clean room (6.6):** research request API, local request-scoped dataset,
  opt-in HMAC-signed external sharing, and approvals per course and learner.
- **Topology enforcement:** denial and tier probes, `linux-4-3` and `linux-4-1`
  converted and verified; exposure labs corrected rather than forced into a
  pivot.
- **Pilot 2 assets:** onboarding coverage, first-15-minutes plan and checklist,
  survey templates, consent statements, recognition for help and contributions,
  and the design standards for language, professional scenarios, discovery,
  graduation, transcripts, and polish.

### Changed

- The workbook is same-origin under `/wiki/` through the proxy; the platform no
  longer advertises a `:8443` origin.
- Journey metadata is excluded from the signed `lab_hash`; a submitted
  competency set must match the server's contract.
- Interface: one primary action per screen; consent withdrawal explains its
  cost; campaign empty state offers the catalogue.

### Migrations

- `0073_campaign_state`, `0074_tickets`, `0075_cleanroom_sessions`.

## [5.62.0] - 2026-11-29

### Added

- **Evidence provenance (6.5):** course, purpose, sensitivity, retention
  policy, destination, and data mode on every evidence record.
- **Per-course data contract and consent:** one versioned contract per course,
  one consent per learner/course/version, modes A/B/C, and an API to publish,
  read, choose, and withdraw.
- **Artifact retention:** `course`, `course+1y`, and `course+3y` policies,
  legal hold, and a dry-run/apply disposal that records a `RetentionRun`.
- **Research approvals:** per-request, per-course institutional approval and
  per-learner approval, with clean-room defaults and enforced field exclusions.
- **Connected journeys (7.1):** the `journey` block, artifact/state registry,
  Linux exposure-to-response campaign manifest, a CI validator with circular
  unlock detection, and the first three labs declaring what they consume and
  produce.
- **Curriculum documents:** revision plan, acceptance tests, instructor kit,
  learner guide, and the connected-journey design.

### Migrations

- `0071_evidence_contract` and `0072_research_requests`.

## [5.61.5] - 2026-11-29

### Fixed

- **Submit without save:** the Submit button graded the stored row, so a learner
  who filled the notebook and pressed Submit without Save draft got
  `No submission found`. The form is saved first.
- **ATT&CK validator:** the submit check read `row.attack_mapping`; the model
  column is `attack_mapping_json`. Both valid and rejected paths are covered.
- **Email links:** invented addresses in lab prose were auto-linked as `mailto:`
  and opened the learner's mail client. Both markdown paths unwrap them; web
  links stay clickable.

### Added

- **Exam mode** for the 11 confirmed assessments: no hints or workbook for
  learners, staff retain both, and the notebook is required.
- **Notebook links** in the workspace tab bar and the RangeBox dock.
- **Notebook guidance:** timeline Now button and format, examples on every
  field, and ATT&CK validation against a bundled 718-technique MITRE catalog
  with autocomplete and the Navigator linked.
- **Curriculum revision plan** and **lab revision acceptance tests** as the
  release gate.
- **Re-attested contract reviews** imported from production: 223 reviewed.

### Changed

- **SWOCTS wallpaper** in the Kali RangeBox (5.61.4), with a fast image overlay
  for hosts that already pulled the base image.

## [5.61.4] - 2026-11-29

### Changed

- **RangeBox wallpaper:** the Kali desktop now carries the SWOCTS Cyber Range
  mark on a dark background instead of the OpenCyberRange shield. The canonical
  `RangeBox/Dockerfile` bakes the asset; `RangeBox/branding.Dockerfile` and
  `scripts/build-rangebox-branding.sh` refresh an existing image without
  rebuilding the Kali tool layer. Running desktops keep the old wallpaper until
  relaunched.

## [5.61.3] - 2026-11-29

### Fixed

- **EICAR lab flag:** the flag was rotated into `/tmp/samples/flag.txt` on the
  evidence server, but `samples.zip` was built at image build time with the
  static flag. Learners read the static flag from the archive and the grader
  expected the rotated one, so a correct answer was rejected. The lab no longer
  declares a flag-render plan; the archive and the grader agree.
- **EICAR hint:** removed the `<target-ip>` placeholder (pasting it made bash
  treat it as input redirection, so curl reported "no URL specified") and
  stopped promising `clamscan` on images that do not ship it.

## [5.61.2] - 2026-11-29

### Fixed

- **Kasm clipboard:** the RangeBox hid its clipboard controls for the Kasm
  transport and never listened for the KasmVNC parent messages, so a learner
  could not paste into or copy out of the desktop. The panel now appears for
  both transports, receives `clipboardrx`, sends `clipboardsnd`, and validates
  the message source. Three bridge tests.

## [5.61.1] - 2026-11-29

### Fixed

- **Lab launch:** the launch path still read `lab.flag`, a column removed from
  the model, so every lab with a flag-render plan raised `AttributeError` and
  surfaced as a failed start. The session flag now comes from the render plan.
- **Contract review export:** the export query now sets `ocr.institution_id`
  before reading a `FORCE ROW LEVEL SECURITY` table, and the signed snapshot
  normalises numeric reliability values the same way the review service does.
  Without both, the export returned zero rows and every signed contract failed
  the offline gate.

### Added

- **223 subject-matter-reviewed contracts** imported with a signed manifest;
  coverage is 100% and the review queue is empty.
- **Topology contract gate:** `scripts/check-lab-topology.py` validates every
  topology block and audits internal/routed claims; the report records 25
  claims across 18 labs, none enforced at runtime yet.

### Changed

- Answer-key hints removed from the capstone, both midterms, the practice
  final, the SUID maze, and eight guided labs; process hints remain.
- ATT&CK mappings corrected (Suricata T1190/T1059, Trailline and Trailline
  T1552); S7comm 60 minutes, SSH basic login 20, Trailline 90.
- NICE mapping added for the status-code lab: 223/223.

## [5.61.0] - 2026-11-28

### Added

- **Evidence notebook (submission object):** a learner can submit the notebook,
  timeline, findings, detection rule, and ATT&CK mapping; required sections come
  from each lab's `evidence_required` and `analyst_finding_required`.
- **Instructor grading:** a course-scoped queue, score, feedback, verdict
  override, and audited regrades.
- **Notebook UI:** learner view at `/labs/:id/submission`; instructor queue at
  `/instructor/submissions/:id`.
- **Status-code trust lab:** `web-2-1-http-status-trust` teaches that 403 and
  404 describe routing and policy, not truth, with a real 403 decoy.
- **Lab-count gate:** `scripts/check-lab-counts.py`; tests compare sources
  instead of a pinned number.

### Security

- Host updater: database dump in backups, `--list-backups`, opt-in `--canary`,
  log rotation, and a non-fatal systemd write on a sudo-less deploy.
- Egress `--audit` reports drift without changing rules.
- Backup GPG is fail-closed and rejects a recipient with no encryption
  capability; a valid key round-trips to a 4.0 MB archive with 2,037 objects.
- TLS expiry check and renewal runbook; dead-man heartbeat and monitoring
  runbook; wiki CSP inline-script hash gate.

## [5.60.0] - 2026-11-28

### Security

- **Exercise tester (RB-03/RB-04):** plaintext flags are redacted from SSE
  events and persisted sections, migration `0069_redact_tester_flags` scrubs
  earlier results, `user_id` overrides are platform-admin only and
  tenant-checked, and step timeouts are coerced before they reach bash.
- **Analytics (RB-05):** the course overview and exercise endpoints now pass
  the minor-filtered `user_ids` set to the pulse and reaction helpers.
- **Admin handlers (RB-01):** 48 async handlers that never awaited no longer
  block the event loop; the RangeBox bridge is offloaded to an executor.
- **Host scripts:** updater signature verification, tag-object binding,
  prerelease filtering, a live-session guard, egress IPv6/dry-run handling,
  pinned Compose, and a `--check-secrets` mode.
- **Nginx:** HSTS, Referrer-Policy, and Permissions-Policy now survive the
  wiki locations that declare their own CSP.

### Added

- `docs/TRACKED-EXCEPTIONS.md` as the register for open findings and accepted
  risks.
- `scripts/audit-privacy-exclusions.py`, `docs/PRIVACY-AUDIT.md`, and a Quality
  gate that regenerates the report and fails on drift.

### Changed

- RB-02 verified: consent and impersonation middleware share the decoded
  payload, so a request decodes its token once.

## [5.59.0] - 2026-11-27

### Added

- **Capstone Builder editor:** `/capstone-builder` turns a role profile into a
  reviewed plan with a validation gate, reasoned waivers, objectives, lab
  sequence, assessments, deliverables, and an evidence map.
- **Capstone plan exports:** Markdown and PDF documents for a saved plan, plus
  download actions in the editor.
- **Per-session flags at scale:** 149 of 222 labs now rotate. The contract adds
  `flag_mode: replace`, which swaps the static value inside an existing report,
  log, history file, or configuration while preserving the content.
- **Runtime verifier:** `scripts/verify-flag-render.sh` builds a lab image and
  runs the launcher override on a Docker host before a batch merges.
- **Flag-exposure audit:** `scripts/audit_flag_exposure.py` separates static
  declarations, templates, and leaked answers; the Quality workflow runs
  `--fail-on-leaks`.
- **Tooling and governance docs:** OSINT and graph tooling register, legal
  readiness checklist, and an upstream licence permission request.

### Changed

- The launcher creates the flag directory before writing `LAB_FLAG`, and
  `windows-2-10` honors the rendered value in its entrypoint.
- Documentation: landing-page README, current claims aligned to the catalogue,
  historical labels, and a browse-by-intent docs index.

### Verification

- Backend pytest: 679 passed, 578 skipped locally.
- Frontend: 81 tests; lint, i18n budget, and build pass.
- Labs: 222 definitions; schema, lint, manifests, and outcomes current.
- Flag audit: 73 static labs, 0 leaked answers; publication audit clean.
- CI and Quality checks: pass at `9ac8a755`.

## [5.58.1] - 2026-11-27

### Changed

- **Documentation-only patch.** The root README is now a 215-line landing page:
  pitch, hero screenshot, audience, workflow, quick start, editions, generated
  track summary, and attribution at the bottom.
- Current claims agree with the 5.58 line across counts, supported versions,
  security policy, the Release 6 scope, the competency framework, next steps,
  and the docs index.
- The Release 5 readiness and scope pages and the 26 November handoff are marked
  historical; the Release 4 notes are marked historical, and the platform badge
  points at the release history.
- Repaired double-encoded punctuation and added a browse-by-intent map to the
  documentation index.

### Verification

- CI and Quality checks: pass at `117cfb36`.
- Backend pytest: 677 passed, 576 skipped locally.
- Links, doc assets, API manual, lab outcomes, manifests, metadata, curriculum
  docs, documentation map, publication audit, and MkDocs strict build: pass.
- Runtime behaviour is unchanged.

## [5.58.0] - 2026-11-27

### Added

- **Per-session flags for baked labs:** the lab contract adds `flag_path`,
  `flag_service`, `flag_command`, and `flag_owner`; a wrapper writes
  `LAB_FLAG`, sets ownership, and execs the original entrypoint. Per-session
  coverage is now 112 of 222 labs, up from 70.
- **Lab friction and LMS gradebook reports:** a course-scoped lab friction CSV
  with start rate, completion, wrong-flag burden, hint use, time, and friction
  flags, plus Canvas, Brightspace, Moodle, and generic gradebook layouts that
  reuse the scoreboard scoring model.
- **Flag-render inference:** a conservative Dockerfile/CMD pass adds flag render
  metadata to 32 baked labs.

### Changed

- **LAB_FLAG for runtime labs:** the four OT PLC servers and the OSINT canary
  read `LAB_FLAG` at startup with a static fallback, and their compose services
  declare the matching flag.
- **Lab base images pinned by digest:** 225 upstream base-image references in
  218 lab Dockerfiles are pinned to multi-arch manifest digests; the image-pin
  checker reports zero unpinned upstream references.
- Flag-render inference combines `ENTRYPOINT` and `CMD` where safe, allows
  non-root home/tmp paths, and picks a unique `/flag.txt` when a Dockerfile
  writes more than one path.

### Verification

- Backend pytest: 677 passed, 576 skipped.
- Lab metadata: 222/222 validated; `lint_labs.py --check`: 0 errors, 0 warnings.
- Frontend lint: 0 errors; i18n and bundle budgets pass.
- OpenAPI export, API manual, lab outcomes, links, and documentation map: pass.
- CI and Quality checks: pass at `551bfead`.

## [5.57.0] - 2026-11-27

### Added

- **Shared curriculum metadata:** all 222 labs now carry `learning_concepts`,
  `competency_tags`, `defensive_skills`, `evidence_required`, and
  `report_questions`, so the catalogue, competency model, and evidence engine
  read the same contract.
- **Lab quality gate:** `scripts/lint_labs.py` checks manifests, workbook concept
  coverage, compose privileges/limits, and image pins; Quality CI runs it.
- **Instructor friction report:** `scripts/lab_friction_report.py` ranks labs by
  completion, failed flags per solve, and hint use.
- **Copyable workspace context:** subnet, target IPs, and the hosts-file block
  have accessible copy controls; a sticky strip shows subnet, targets, and hint
  usage.
- **Per-session flags:** environment-driven labs now receive a unique
  `OCR{...}` value at launch and store its hash on the session. 70 of 222 labs
  rotate; baked-flag labs remain on the shared hash.

### Fixed

- Skill DNA ignores placeholder completions with an empty flag.
- Celebration Wall toggle, minor exclusion, and opt-out rejection are covered.
- Workbook defensive takeaways are normalized; 20 pages gained the missing
  section.
- ID token validation, NHI rotation, mover access, media provenance, and
  OSINT exposure evidence are documented in the reviewed labs.

### Verification

- Backend pytest: 675 passed, 573 skipped.
- Lab schema: 222/222; `validate-lab`: 222 labs, 0 errors.
- `lab_qa --static`: 0 errors, 14 warnings.
- CI and Quality checks: pass.

## [5.56.4] - 2026-11-26

### Fixed

- **Security test expectations:** break-glass tests now approve private grants
  with a second admin, competency review counts are 222, and the recovery-code
  hashing test enables MFA first.
- **API manual:** regenerated for the RBAC drift endpoint.
- **i18n baseline:** recorded the reviewed survey response label.

This is a test and documentation patch; the runtime code is unchanged from
5.56.3.

## [5.56.3] - 2026-11-26

### Fixed

- **Analytics privacy:** under-18 learners are excluded from pulse comments and
  survey responses before the suppression cell is calculated. Survey responses
  now carry a keyed pseudonymous id instead of the raw user id and display name.
- **RBAC course scope:** teaching assistants, mentors, and co-instructors are
  recognised through `CourseStaff` in the central authorization branch, so the
  reviewed matrix and the enforcement agree. Added a YAML-vs-live RBAC drift
  report and pruning for permissions removed from the catalog.
- **Break-glass:** approval is required by default, private permissions always
  require a second operator, and the admin approval check uses the role instead
  of a non-existent attribute.
- **MFA:** TOTP codes are single-use through a stored timestep, recovery codes
  use Argon2id with legacy verification, and legacy plaintext TOTP secrets are
  re-encrypted at startup.

### Added

- Release test matrix and runner, accessibility test kit, lab QA/workbook
  pipeline, and the first-time user test kit.

## [5.56.2] - 2026-11-26

### Added

- **Karate API-testing chapter:** `SWSEC02` adds four CTF-style labs under
  Software Security. The labs teach a first feature, assertions and data
  tables, token reuse, and negative testing, with a deterministic shared target,
  progressive hints, solver steps, and workbook pages.
- **Documentation governance:** ten NIST CSF-aligned groups cover every
  `docs/**/*.md`, a required review form records requirement acknowledgment,
  relevance and quality scores, review cadence, labels, and storage/retention,
  and `scripts/documentation_map.py --check` runs in the Quality workflow.
- **Developer onboarding guide:** `.onboarding-docs/` explains the platform,
  deployment, hardware, OS, stack, subsystems, storage, fixtures, and the major
  backend and frontend features.
- **Blackbox security suite:** `security-tests/karate/` covers authentication,
  access control, input safety, uploads, and privacy with disposable fixtures
  and cleanup.

### Fixed

- **Curriculum framework map:** added the missing WIN11, WEB11, and FOR03B
  chapters and the chapter defaults needed for all 44 previously unmapped labs.
- **Catalogue counts:** the tree now has 222 lab definitions, 211
  workbook-mapped labs, 175 public exercises, and 197 pending competency
  reviews.

## [5.56.1] - 2026-11-26

### Fixed

- **Generated assessment records:** regenerated the competency review queue,
  lab outcomes, and NICE lab mappings for the new 218-lab catalogue. The new
  researcher self-audit lab now has a provisional NICE mapping.
- **Count assertions:** the competency coverage, metadata-contract, lab-outcome,
  and competency-review tests now assert 218 labs and 193 pending reviews.
- **NICE reference:** the NICE mapping matrix records the v2.2.0 snapshot, the
  26 November 2026 review date, and the NIST CPRT catalogue link. The OSINT row
  now lists six labs, including the self-audit.

## [5.56.0] - 2026-11-26

### Added

- **Researcher self-audit lab:** `osint-1-4-researcher-self-audit` adds a safe,
  offline OSINT target where learners audit a fictional researcher's public
  profile, search results, synthetic breach record, photo metadata, and stale
  forum trail. The workbook asks for a finding, action, owner, and verification
  date, and the review ticket reveals the flag in its source. Every person and
  record is synthetic; no live target is used.
- **Workbook and assessment:** the OSINT Foundations chapter now has a sixth
  exercise, a self-audit walkthrough, a remediation table, and a chapter-review
  update. The generated tester manifest and competency contract are included.
- **Reference path:** the chapter review links the University of Toronto OSINT
  self-audit guide as additional reading, not as copied lab content.
- **Content counts:** the catalogue now has 218 lab definitions, 207
  workbook-mapped labs, and 171 public exercises.

## [5.55.2] - 2026-11-26

### Fixed

- **Career pathway to catalogue mapping:** the pathway data uses manifest ids
  (`webpt`, `linpt`, `winpt`, `netfor`) while the catalogue uses database track
  slugs (`web`, `linux`, `windows`, `network`). The mismatch hid every track in
  some pathways; Penetration Tester returned no tracks at all and SOC Analyst
  lost its core Windows, Linux, and Network tracks. A shared canonical mapping
  now translates manifest ids before the visibility filter and the role
  readiness calculations.
- **Role readiness evidence:** the next-workbook selection and completed-role
  evidence count now use the same canonical mapping, so readiness no longer
  ignores work in the mapped tracks.
- **Regression tests:** the pathway catalogue, the `role` query filter, and the
  alias translation now assert the canonical slugs, including the complete
  Penetration Tester set.

## [5.55.1] - 2026-11-26

### Changed

- **URL-backed exercise focus:** the Exercises hub now keeps `view` and
  `target` in the URL (`?view=focused&target=...` or `?view=all`), so refresh,
  deep links, and back/forward restore the same state.
- **Server-side narrowing:** `GET /api/exercises/tracks` accepts an optional
  `role` career-pathway id and returns only the tracks visible to that learner
  and aligned with the pathway. The response includes `total_tracks` for the
  "X of Y" label, so a focused page does not download the full catalogue.
- **Least privilege:** the role filter is applied after the existing visibility
  and course-assignment checks. It can only narrow the result, never add a
  hidden or unavailable track. An unknown pathway returns an empty focused list,
  and the UI offers the full catalogue.
- **API manual:** the tracks endpoint now documents the optional `role` query
  parameter.
- **Role catalogue cleanup:** the pathway catalogue exposes the `tracks` mapping
  needed by the catalogue and no longer carries the unused `categories` field.

## [5.55.0] - 2026-11-26

### Added

- **Career-focused exercise catalogue:** the Exercises hub now shows the tracks
  aligned with the learner's career target, and new learners start on the
  **Cybersecurity Foundations** pathway. A focus bar shows how many tracks are in
  view, the career-target selector can be changed in place, and the full
  catalogue remains one click away.
- **Progressive first screen:** learners with fewer than three completed
  exercises default to the focused view. The focus is a preference, not a lock;
  when every track in the focus is complete, the page marks the pathway complete
  and invites exploration of the full catalogue.
- **Dashboard consistency:** the student dashboard's **Track progress** card
  follows the same career target and links to the focused catalogue. The role
  catalogue now exposes each pathway's track mapping so both views use one
  source of truth.
- **Learner guide:** the Exercises hub and dashboard pages describe the focus,
  the career-target selector, and how to open all tracks.

## [5.54.2] - 2026-11-26

### Fixed

- **Split-layout wiki build:** `scripts/deploy-updates.sh` imported a removed
  `build_all_wikis` helper and required a root `mkdocs.yml` that this repository
  no longer tracks, so the development wiki volume was never rebuilt. The
  updater now runs the same one-shot `wiki-builder` service as production,
  adds the service to the development compose, and writes a local
  `docker-compose.wiki-builder.yml` override for legacy root compose files. The
  builder reads `Workbook/`, `Manual-Lite/`, `tools/wiki-gen/`, `mkdocs*.yml`,
  and `wikis.yaml` directly, so no root `mkdocs.yml` is required.
- **Deployment runbook:** the split-layout section now records the shared wiki
  builder and the lack of a root `mkdocs.yml` dependency.

## [5.54.1] - 2026-11-26

### Fixed

- **Briefing pop-out workbook link:** the pop-out now computes the workbook URL
  from the shared wiki-origin reference instead of freezing the value when the
  route mounts. `App.vue` loads `/api/config/public` asynchronously, so a
  relative first URL is replaced with the configured wiki origin (for example
  `https://<host>:8443`) when the config arrives. The regression is covered by
  a frontend test.

## [5.54.0] - 2026-11-26

### Added

- **Exercise briefing tab and pop-out:** the exercise workspace now has a
  read-only **Briefing** tab beside Desktop, Exercise, and Workbook. It shows
  the scenario, objectives, target hostnames, workbook link, and the hints the
  learner has already unlocked. The selected tab stays in the URL
  (`?tab=briefing`).
- **Read-only pop-out:** a **Pop out briefing** action opens
  `/exercises/:trackSlug/briefing` without app chrome or an opener reference.
  The tab and the pop-out render the same `ExerciseBrief` component, so the
  content cannot drift. Wide layouts expose the same pop-out from the Scenario
  panel. The pop-out supports print and a 375 px viewport, and neither view
  contains the flag, VPN keys, or learner PII.
- **Shared lab markdown path:** `utils/markdown.js` now owns the placeholder
  escaping and hard-wrap unwrapping used by scenarios and hints, and
  `utils/workbook.js` resolves the workbook link for both views.

## [5.53.1] - 2026-11-26

### Fixed

- **HA status data path:** the production and development compose files now
  mount `/var/lib/ocr-ha` read-only on the backend, so the host collector's
  snapshot is visible to the HA card. The mount is harmless on single-host
  installs; the card stays hidden until the file exists.

## [5.53.0] - 2026-11-26

### Added

- **Read-only HA status:** a new admin endpoint `GET /api/admin/system/ha` and a
  Health card. The backend reads the host collector's fixed
  `/var/lib/ocr-ha/status.json`, sanitises the known fields, caches for 15
  seconds, applies the 90-second staleness rule, and derives
  `ok` / `warning` / `error` / `unknown`. There is no query parameter, write
  path, or peer probe, and single-node installs hide the card.
- **HA attention entries:** `system_status()` reports replication and witness
  problems only when a snapshot file exists.
- **HA operations reference:** the read-only witness endpoint, the 30-second
  host collector, systemd units, and the read-only API mount live in the HA
  repository.

## [5.52.10] - 2026-11-26

### Fixed

- **RangeBox proxy lookup:** `get_rangebox_ip()` now returns `None` when the
  proxy network or its subnet is missing instead of falling back to the base
  `.2` address, which can belong to another lab now that proxy blocks move. The
  VNC and admin status paths already fail closed.

## [5.52.9] - 2026-11-26

### Fixed

- **Split-layout deploy:** the backend sync now preserves `run-state`, so a
  deploy no longer wipes exercise-tester or impersonation state.

### Added

- **Threat-feed refresh helper:** `scripts/refresh-threat-snapshots.sh`
  downloads the current DB-IP Lite database, regenerates both snapshots into a
  review directory, validates them through the backend services, and prints a
  diff. The operations guide documents a weekly cron, and a weekly OpenCode
  check prompts a reviewed signed release.

## [5.52.8] - 2026-11-26

### Changed

- **Threat-map feeds:** the hostile-infrastructure snapshot now includes curated
  DShield (30-day subnets via FireWALL-E), Blocklist.de, abuse.ch Feodo Tracker,
  OffSeq Mirage (CC BY 4.0), and IPsum level 3 (Unlicense) feeds alongside the
  FireHOL iplists. The refreshed snapshot reports `519,839` entries across `152`
  countries and `13` categories.
- **Split-layout deploys:** `scripts/deploy-updates.sh` no longer excludes all of
  `backend/app/data`. Release data such as pathways, question banks, the runtime
  integrity manifest, and the threat snapshots now follows the checked-out tag;
  backups and the external-dataset cache remain in place.
- **Snapshot cadence:** the operations guide now recommends a weekly snapshot
  with the daily upstream feeds and RansomLook every one to three days.

## [5.52.7] - 2026-11-26

### Changed

- **Threat-awareness snapshots:** refreshed both release snapshots. Hostile
  infrastructure now reports `467,952` entries across `147` countries from the
  FireHOL feeds with DB-IP Lite `2026-11` attribution; ransomware activity
  reports `325` posts in the last seven days across `15` groups from RansomLook.
  Both remain aggregated, address-free release artifacts.
- **Refresh cadence:** the operations guide now suggests refreshing RansomLook
  every one to three days (weekly at minimum) and FireHOL weekly alongside the
  monthly DB-IP file.

## [5.52.6] - 2026-11-26

### Fixed

- **RangeBox proxy reattach:** after a backend restart, sessions allocated to a
  later `/29` block were reattached with an out-of-subnet `.3` address and lost
  their VNC path. The reattach address is now derived from the network's real
  subnet.
- **Workbook origin default:** a TLS deployment derives
  `https://<host>:8443` when `wiki_origin` is empty, so a fresh install gets the
  cross-origin workbook frame instead of the opaque same-origin sandbox that
  makes MkDocs Material throw `SecurityError` on `localStorage`. Enrolled and
  admin course wikis now receive the dynamic `frame-ancestors` value too.
- **Publication hygiene:** release notes use placeholders instead of the live
  platform hostname, and the Arkime lab README no longer prints its flag.

### Changed

- The API reference manual is regenerated for the current OpenAPI schema.

## [5.52.5] - 2026-11-26

### Fixed

- **RangeBox proxy networks:** a second lab for the same user reused the same
  `10.200.<user>.0/29` block while the previous lab's proxy network still
  existed, so Docker answered `invalid pool request: Pool overlaps` and the new
  desktop lost its VNC path. The allocator now walks the user's `/24` in `/29`
  steps, and the RangeBox/backend addresses are derived from the block actually
  allocated instead of assuming `.2`/`.3`.
- **Workbook sandbox:** production serves the wiki from
  `https://<host>:8443` (`wiki_origin`), so the framed workbook is a separate
  origin. MkDocs Material can use `localStorage` again; the same-origin
  sandbox had thrown `SecurityError` on every page.
- **Workspace regression:** the walkthrough now verifies the framed workbook
  rendered a page, follows the workbook size labels, accepts the in-app Stop
  confirmation, and ignores KasmVNC teardown noise.

## [5.52.4] - 2026-11-26

### Fixed

- **Workbook "Open in new tab":** the handler refreshed the wiki cookie with an
  `await` before calling `window.open`, which browsers treat as a blocked popup.
  The tab now opens synchronously and the cookie refresh runs after it.
- **Workspace regression:** the walkthrough accepts the in-app Stop
  confirmation, follows the Shrink/Expand workbook labels, verifies the framed
  workbook rendered a page instead of the login shell, and ignores KasmVNC
  WebRTC teardown noise.

## [5.52.3] - 2026-11-26

### Fixed

- **Warning text contrast:** the learning-analytics early-signal note and the
  intermediate track tag used the status colour as body text (2.91:1 on the
  light theme). They now use a `--warning-text` token with a 4.5:1 ratio in the
  dark, light, and high-contrast themes.
- **Exercises heading order:** track cards use `h2` under the page `h1`, so the
  list no longer skips a heading level for screen-reader navigation.

### Verified

- Three-role automated pass (administrator, instructor, student at 1440 px and
  390 px): no horizontal overflow, visible focus ring on every page, scoped
  table headers, accessible names on every control, and decorative logos
  correctly exposed as `alt=""`.

## [5.52.2] - 2026-11-26

### Fixed

- **Exercise workspace layout:** RangeBox and exercise details share the left
  column, with the workbook as a full-height right pane. The lower exercise
  pane now matches the desktop width instead of stretching underneath it, and
  the wide-screen split defaults to a taller desktop.
- **Workbook iframe authentication:** the workspace waits for the wiki session
  cookie before revealing the framed workbook. The first request used to race
  the cookie and land on the login shell, which rendered as a white page with
  only the skip link and logo.
- **Exercise feedback prompt:** **Was this exercise useful?** is hidden until
  the exercise is completed, rather than shown disabled while it is running.

### Changed

- **Workspace chrome:** knowledge check and the CyberChef, OT Scan, ATT&CK, and
  ZAP launchers collapse into one **Tools** menu. Briefing, targets, and the
  flag come first; supporting evidence, disclosures, and hints follow below.
- **Accessibility:** administrator and instructor tables declare `scope="col"`
  so screen readers associate header cells with their columns.

## [5.52.1] - 2026-11-26

### Fixed

- **WireGuard route verifier:** the operator script assumed a single
  `AllowedIPs` network. It now accepts the current lab `/24` plus server `/32`
  route set and reports unexpected routes.
- **WireGuard peers:** synced two active student configs that had no Peer
  Manager peer, then verified all 11 clients across 217 labs.

### Changed

- **Accessibility:** added a global visible `:focus-visible` ring for links,
  buttons, native form controls, navigation items, and tabbable elements.
- **Administrator and instructor dashboards:** added the restrained accent hero
  treatment already used on the student dashboard and profile, and moved
  essential subtitle copy from muted to secondary contrast.
- Updated the README, SECURITY supported versions, LICENSING release status,
  supported-versions page, deployment runbook, release index, and release notes
  for 5.52.1.

## [5.52.0] - 2026-11-25

### Changed

- **Quiz consistency:** exercise knowledge checks and level quizzes now share
  the same numbered question navigation, **Previous question** / **Next
  question** controls, answered count, separate submission panel, unanswered
  warning, and confirmation step introduced for practice exams.
- **Semantics preserved:** the exercise knowledge check submits as a benchmark,
  while the level quiz submits for the certificate and records the score.
- **Shared components:** added `QuizQuestionDots`, `QuizNavigation`, and
  `QuizSubmitPanel`, with component tests for navigation, jump state, warning,
  confirmation, and cancel behaviour.
- Updated the student manual, README, SECURITY supported versions, LICENSING
  release status, release index, and deployment runbook for 5.52.0.

## [5.51.2] - 2026-11-25

### Changed

- **Practice exams:** replaced the compact Previous / Next / Submit row with a
  full-width question navigation bar and a separate submission panel. The
  submit action is now labelled **Submit for final mark**, warns when questions
  are unanswered, and asks for confirmation before ending the attempt.
- **Analyst answers:** replaced the long exercise `<select>` with a searchable,
  track-grouped exercise library, saved-state badges, and an editor that opens
  the most recent saved answer. The page now uses the shared theme tokens and a
  responsive two-pane layout.
- **Journey & mission:** removed the hard-coded light archive panel that
  appeared as a large white block in dark and high-contrast themes. The archive
  now uses theme tokens, observation counts, and a two-column layout; the
  current mission and picker headers have clearer hierarchy.
- Updated the user manual, README, SECURITY supported versions, and LICENSING
  release status to match the current UI and 5.51.2 release.

## [5.51.1] - 2026-11-25

### Fixed

- Moved the tools catalogue from `/tools` to `/toolbox`. Nginx serves the static `/tools/` directory for CyberChef, OT scan, and the ZAP planner, so `/tools` redirected to a 403 directory page instead of the SPA. Static tool URLs under `/tools/...` are unchanged.

## [5.51.0] - 2026-11-25

Navigation, tools, the interactive threat map, and the ZAP baseline triage lab.

### Navigation and labels

- Regrouped the learner sidebar into **Workspace**, **Learn**, **Tools**, **Your progress**, and **Explore**. Routes and permissions are unchanged.
- Renamed labels to match the pages they open: **Analyst answers** (the written-answer workflow, not an answer key), **Journey & mission**, **Impact & recognition**, **Evidence portfolio**, **Threat map**, **Course workspace**, **Exercise authoring**, **Course catalogue**, **Exercise library**, **Sessions & activity**, **System health**, and **Platform settings**.
- Made the **Tools** section available to every role and moved it above the progress sections so it is reachable without scrolling past two long groups.
- Made the user manual visible to all authenticated users. The guided tour now points at Dashboard and RangeBox instead of the removed duplicate VPN Setup item.

### Tools

- Added **Tools → All tools** (`/tools`), a single catalogue for CyberChef, OT scan, ATT&CK Navigator, and the new ZAP planner. Every card opens the same allow-listed, sandboxed panel.
- Added the **OWASP ZAP scan planner** (`/tools/zap-scan/`): baseline and full-scan command builder, Docker/local runner, report formats, authorisation gate, and triage checklist. It does not run a scan or send network requests. See `docs/ZAP-SCAN-PLANNER.md`.
- Added ZAP to the active-lab toolbar and shipped the `web-11-11-zap-baseline-triage` lab.
- Added `worldMap.js` for the threat map from public-domain Natural Earth 110m data.

### Threat awareness

- Replaced the country bar list with an interactive, privacy-safe threat map: country markers, region and bucket filters, a keyboard-friendly hotspot list, a selected-country detail panel, and a local three-question challenge. The map uses aggregate counts only and labels itself as a snapshot, not live telemetry.
- Limited the ransomware group list to the top eight with a "Show all" control, and fixed the broken "Posts · last 7 days" labels.
- Added frontend tests for the map, the challenge, the tool catalogue, and the sidebar groups.

### Labs

- Added `web-11-11-zap-baseline-triage`: a Web application security lab with a disposable Flask practice app, a public export directory, missing headers, and a synthetic assessment token. The learner runs a ZAP baseline scan, triages the report, confirms directory browsing by hand, and writes a remediation and retest note. The lab is listed under MAS-06 in the modern AppSec pathway and has a workbook page.
- Added `network-2-7-arkime-session-triage`: an advanced, course-visible traffic-analysis lab using Arkime 6.9.2 and OpenSearch 2.19.3. The stack is pinned, runs non-root, keeps OpenSearch off the student bridge and seeds a synthetic capture; the analyst role can search sessions but cannot download the PCAP. The lab maps to the new DET-08 pathway module and passes the three-run live harness.

### Threat awareness data

- Documented GeoIP source options: DB-IP upstream and the WP Statistics mirror, the GeoForge licence and build assessment, and the HackerTarget/ipgeolocation.io rate limits.

## [5.50.1] - 2026-11-24

Live threat-map snapshot.

### Threat awareness

- Refreshed the FireHOL snapshot with DB-IP Lite country attribution: 469,828 entries across 148 countries. The sample banner is gone for both sections.
- Added `--require-geoip` to refuse an all-unknown snapshot and documented DB-IP Lite, GeoLite2, and the 50-lookup HackerTarget limit.
- Recorded the DB-IP CC BY 4.0 attribution in the snapshot and third-party notices.

## [5.50.0] - 2026-11-24

Tenant-isolation tooling, the competency review campaign, and a live ransomware
snapshot.

### Competency review

- Added the campaign plan: 25/215 progress, the 25-draft first batch, and the 30 highest-use pending labs ranked from production usage.
- Seeded the 25 unsigned drafts on production so the first batch can be signed where the export gate runs.

### Tenant isolation

- Added `scripts/check-tenant-isolation.py`: it audits the column, index, forced RLS, four policies, and derivation trigger on all 47 tenant tables, then probes every table as a foreign tenant that owns nothing.
- The audit passes on development and production as the runtime role with zero leaked rows.
- Added the two-tenant pilot runbook and classified `users` as the tenant source outside RLS by design.
- Added ADR 0010: the consent-subsystem RLS design, gated on the pilot, with pre-read tenant stamping and the subject-only suppression exception.
- Added `scripts/check-tenant-pilot-api.py` for two-token course, evidence, catalogue, and admin cross-tenant probes.
- Added the `ocr-labd` host harness: disposable container, status, stop, invalid ids, and audit-log checks.

### Threat awareness

- Refreshed the RansomLook snapshot with live aggregate data (291 posts in 7 days, 15 groups). The ransomware section no longer shows the sample banner.

## [5.49.0] - 2026-11-24

Course-owned content row-level security.

### Course-owned RLS

- Added migration `0067_course_content_rls`: `institution_id` on the six course-owned content tables, derived from `course_id`, with forced RLS and the four tenant policies.
- Extended the two-institution probe to a course-owned table; the enforced set is now 47 tables.
- Documented the consent subsystem as the next RLS wave; auth tables stay outside RLS by design.

## [5.48.0] - 2026-11-24

Tenant baseline migration and a fully reconciled schema.

### Tenant baseline

- Added migration `0066_tenant_baseline`: idempotent `institution_id` columns, defaults, `NOT NULL`, and indexes for the 20 runtime tenant tables.
- Added `institution_id` to the 18 models that lacked it and declared the two remaining readiness indexes.
- Alembic drift is **0** on development and production; the restore-drift gate now defaults to 0.
- Triggers and RLS policies remain runtime-managed pending the multi-tenant rollout.

## [5.47.0] - 2026-11-24

Threat intelligence, host-agent operations, and database model alignment.

### Threat awareness

- Added an aggregated ransomware-activity section sourced from RansomLook `/api/stats` and `/api/hot`: totals and top group names/counts only, with CC BY 4.0 attribution.
- Added `scripts/fetch-ransomware-feed.py` and `GET /api/ransomware-activity`; the service reads only allow-listed aggregate fields, so victim names, post links, crypto addresses, and peer addresses cannot reach the UI.
- Added ADR 0009: Global Threat Map rejected, RansomLook aggregate data accepted, Violations Watch rejected on legal and safeguarding grounds.

### Database

- Declared the seven runtime/legacy indexes in the models, including the partial unique one-active-session guard on `lab_sessions`.
- Aligned `portfolio_share_tokens`, `readiness_lab_reviews`, and `readiness_student_notes` to the database's `NOT NULL DEFAULT 'default'` `institution_id`.
- Development Alembic drift falls from 48 to a planned 38 operations; the remainder is tenant `institution_id` DDL.

### Host agent

- Implemented read-only `GET /v1/status/<lab_id>` in `ocr-labd`: validated lab id, fixed `docker inspect`, mapped state, and audited denials/failures.
- Implemented `POST /v1/stop` behind an explicit `--enable-stop` flag; it is refused with `501` by default and treats an already-stopped container as idempotent success.
- Expanded the CI smoke check with fake-runtime and mocked-Docker cases for status, stop, invalid ids, missing containers, disabled mutations, and runtime failures.
- Spawn, isolation, and mirror routes remain `501` until validated against the lab harness.

## [5.46.2] - 2026-11-24

Release metadata fix.

### Release engineering

- Regenerated `software-integrity.json` so its `release` field matches the tagged release. The 5.46.0 and 5.46.1 manifests still reported `5.45.0`, which failed the CI integrity gate.
- Added a release-preparation checklist covering the integrity manifest, supply-chain lock, and signature order.

## [5.46.1] - 2026-11-24

Threat-awareness panel design-system alignment.

### Design

- Replaced ad-hoc surfaces with the platform tokens (`--bg-secondary`, `--border-color`, `--text-secondary`, `--accent-bg`, `--warning-bg`) so the panel renders correctly in dark, light, and high-contrast themes.
- Bars now scale to the largest row for legibility and expose `role="progressbar"` with `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, and a per-row label.
- Added an empty state, a 1080px reading column, a 640px responsive rule, focus-visible outlines, and reduced-motion handling.
- Moved counts and percentages to readable text roles instead of muted body copy.

## [5.46.0] - 2026-11-24

Host-agent spike, aggregated threat awareness, restore-drift gate, and
dependency currency.

### Operations

- Added `scripts/check-restore-drift.sh`, which restores the newest backup into a scratch database, migrates it, and enforces the 48-operation drift budget.
- Added the weekly dependency-currency report and documented the patch, base-image, and major-upgrade cadence.
- Seeded 25 unsigned legacy contract drafts on development for subject-matter sign-off.

### Host-agent spike

- Added `platform/labd/ocr_labd.py`, a loopback, token-authenticated agent skeleton with a fixed operation list and no arbitrary exec. Mutating routes return `501` until validated.
- Added the `ocr-labd.service` systemd unit, a CI boundary check, and ADR 0007 acceptance for the spike.
- Production remains on the pre-baked helper image and restricted socket proxy until the lab harness passes.

### Threat awareness

- Added a first-party, aggregated Threat Awareness panel at `/threat-awareness` and `GET /api/threat-awareness`. It returns country and feed counts only, with no individual address, hostname, or simulated attack path.
- Added `scripts/fetch-threat-feed.py` for offline refresh with a minimum bucket size, and [ADR 0008](docs/decisions/0008-threat-awareness.md) rejecting the GPL-3.0 Global Threat Map integration.
- Ships with a labelled sample snapshot; a live refresh is an explicit operations action.

## [5.45.0] - 2026-11-24

Database schema alignment: model index cleanup, missing FK indexes, the
WebSocket ticket model, legacy Kali column removal, descending index alignment,
and the host-isolation ADR and drift inventory.

### Alembic model alignment

- Added the `WebSocketTicket` model and migration `0064_ws_tickets`; removed the runtime `ws_tickets` DDL from startup.
- Removed 24 redundant `id` index declarations from the models and added migration `0063_missing_fk_indexes` for the 10 model-declared FK indexes missing from restored databases.
- Added the Docker host-isolation ADR and the classified Alembic drift inventory.

## [5.44.0] - 2026-11-24

Security verification and hardening: shared login-failure throttling, admin
tenant-isolation regression coverage, and an Alembic autogenerate guard.

### Alembic safety guard

- Added `scripts/check-alembic-safety.py` and the Alembic baseline guide. CI rejects autogenerate usage and verifies one linear head.

### Shared login throttle

- Login-failure backoff now uses the configured Valkey/Redis store with a bounded in-process fallback, so multiple workers share the same limit.

### Admin tenant isolation

- Added cross-tenant regression tests for the pending and locked account lists, user details, and activity log. The user, stats, activity, and course admin reads are now covered by tests.

## [5.43.1] - 2026-11-24

Patch: the in-place deploy and installer now run the helper-image build script
by path with bash, and the script is marked executable. A fresh deploy can no
longer skip the pinned `ocr-lab/netprobe:1.0` image.

## [5.43.0] - 2026-11-24

Dependency refresh and Docker helper hardening: current patch-level backend
packages and a pinned helper image that removes runtime package installation
from the privileged network helpers.

### Dependency refresh

- Updated FastAPI to `0.165.0`, SQLAlchemy to `2.1.9`, Pydantic to `2.14.4`, and pydantic-settings to `2.16.3`. The full backend suite passes.

### Docker helper image

- Added `ocr-lab/netprobe:1.0`, a digest-pinned Alpine image with `iproute2`, `iptables`, and `bridge-utils`.
- Replaced the runtime `alpine:latest` / `alpine:3.19` pulls and `apk add` calls in the Docker network helpers.
- Build the helper image during in-place deploy, development sync, and fresh install.

## [5.42.0] - 2026-11-24

Release 6 review operations, learner-visible contract state, workbook reliability,
security hardening, and database index hygiene.

### Competency review export

- Added `scripts/export-contract-reviews.py` with a pseudonymous signed-review
  manifest, a private administrator export, an overrides writer, and an offline
  `--check` gate that refuses a reviewed YAML entry without a matching signed
  review.
- Added `app.services.competency_contract_integrity` so the review service and
  the offline gate share the contract, lab, and taxonomy hashing rules.
- The contract generator now accepts a full signed `evidence` list and
  `assessment_criteria` from the overrides file and round-trips them.

### Learner-visible contract status

- The exercise page now marks the competency mapping provisional when the
  contract is pending, stale, overdue, or changes-requested. The notice does not
  block the lab or expose reviewer details. A compact **Mapping review** badge
  marks stale, overdue, and changes-requested labs in the exercise list.
- **My Evidence** now marks each record provisional when its lab contract is
  pending, stale, overdue, or changes-requested.

### Workbook reader

- The workbook link now opens a blank window, refreshes the HttpOnly wiki cookie,
  and then navigates. Opening the wiki first raced the cookie request and could
  land on the SPA login on a slow connection.

### Security and database hardening

- Cross-worker exercise-tester, impersonation, and stress-run state now lives
  under `/app/run-state` (mode 750), not the shared `/tmp`.
- `WG_ENCRYPTION_KEY` and previous rotation keys are validated as Fernet keys at
  startup.
- Topology `security_opt` must be a string list keeping `no-new-privileges`, and
  `http_port` rejects booleans, non-integers, and values outside 1-65535.
- The HIBP password lookup digest is marked `usedforsecurity=False`.
- Migrations `0061` and `0062` remove redundant indexes and add indexes for the
  instructor course filter and lab-session FK.
- Added the code, database, dependency, and host-currency review record.

## [5.41.0] - 2026-11-24

Contract-review operations and evidence-reporting corrections: the instructor
contract-review dashboard with sign-off and cycle tracking, evidence-review
analytics and decision-flow fixes, lab framing and console corrections, and
migration `0060_competency_reviews`.

### Contract review

- Added `/contract-review` for instructors and administrators: a cycle queue
  with status chips and filters, competency and evidence weight editors,
  reliability and criteria, a 6/12/24-month cycle selector, attestation, draft
  save, sign-off, history, and an administrator export-ready panel.
- Added `GET /api/competency-reviews/catalogue` with the taxonomy domains,
  competencies, evidence types, and cycle lengths.
- Added migration `0060_competency_reviews` with tenant scope, one active signed
  review per institution and lab, and an immutable-signature guard.

### Evidence review

- Corrected the analytics denominators: minors are excluded for non-admin
  viewers, superseded evidence is excluded, accepted-of-decided rates replace
  raw acceptance, and suppressed rates return null rather than zero.
- Weakest and strongest competency slices require at least five learners.
- The review queue accepts an optional `learner_id` filter without changing its
  oldest-first order.
- Fixed the post-decision state so a successful decision no longer shows a stale
  error, and the workbench advances to the next item.

### Security and reliability

- The SPA document, HTTPS server, and shared security-header snippet now agree on
  `frame-src` for dynamic lab targets while the workbook stays pinned to :8443.
- The shared-VM console placeholder is neutral and explains the manual-close
  fallback instead of showing a false "Connecting" state.
- Corrected the revocation docstring (the policy fails closed) and WebSocket
  ticket expiry timezone handling.
- Login-streak awards now retry on deadlock; recent completion ordering has a
  deterministic tie-breaker.

## [5.40.0] - 2026-11-24

Release 6 foundation and capstone planning: object coverage audit, quiz
competency mappings, learner-visible unmeasured rule, capstone planner with
saved plans and approval, and migration `0059_capstone_plans`.

### Release 6 foundation

- Added `scripts/audit-release6-coverage.py`, which audits every lab contract,
  certification quiz pathway, exercise quiz, capstone, and badge. CI runs it with
  `--fail-on-gaps`; `--require-reviewed` is the 6.0 gate.
- Added competency mappings to all nine certification quiz pathways.
- Added `scripts/competency-review-packet.py` and the competency review guide.
  Reviews are recorded in `competency-contract-overrides.yaml`, not the generated
  contract file.
- Applied the learner-visible rule to Cyber DNA, the portfolio, the competency
  taxonomy, and the instructor readiness panel. A null score renders as
  unmeasured, not zero, with a component regression test.
- Added the admin question-bank per-domain count and thin-domain highlight.

### Capstone planning

- Added `GET /api/capstones/profiles` and `POST /api/capstones/plan`, a
  deterministic planner over reviewed contracts with a validation gate.
- Added saved plans, versioning, approval, and archive at
  `/api/capstones/plans`. Approval requires the validation gate to pass and does
  not publish anything.
- Added migration `0059_capstone_plans` with forced tenant RLS.

## [5.39.0] - 2026-11-24

Release 6 foundations: evidence appeals, learner journeys, the Cyber Legacy
layer (impact, recognition, and the Living Archive), standalone certification
practice, programme analytics, and migrations `0054`–`0058`.

### Evidence review workflow

- Added the evidence reviewer surface at `/evidence-review` for instructors and
  administrators: queue, learner identity, source, rubric criteria and levels,
  prior decisions, and the accept / request-more / reject form.
- Added `GET /api/evidence/rubrics` to expose the versioned rubric registry and
  included the learner identity in the evidence payload for authorized
  reviewers.
- Added the `automatic-check` rubric and background adapters for correct flags
  and passed exercise knowledge checks. The adapters use the reviewed lab
  contract, append a system review, and are idempotent.
- Added workbook answer capture at `/workbook-answers`. Each distinct answer
  version is snapshotted into the evidence ledger with the `analyst-answer`
  rubric and waits in the instructor review queue; the review surface shows the
  submitted text.
- Added an evidence operations summary to the review surface: status totals,
  backlog age, source and rubric mix, strongest and weakest competencies,
  workbook/documentation coverage, a 30-day confidence trend, accepted rate,
  evidence per learner, and recent decisions. Aggregates below five learners are
  suppressed for non-admin reviewers.
- Added the program-layer design for persistent organizations, the scenario
  engine, the Cyber Transcript, and programme analytics, with strongest/weakest
  competency, graduation readiness, and programme-effectiveness definitions.
- Added evidence appeals: a learner can request one second review of a rejected
  record; a reviewer accepts or rejects the appeal with notes, and an accepted
  appeal returns the evidence to `in_review`. Added the learner **My Evidence**
  page and the reviewer appeal queue.
- Added learner-chosen journeys at `/journey` and `GET/PUT /api/journeys`. A
  journey maps a mission to existing competencies and a first step; switching
  direction keeps all evidence. Added the eight traditions (Protection,
  Creation, Discovery, Stewardship, Illumination, Connection, Service, Judgment)
  and mission filtering on the journey page.
- Added the impact ledger at `/impact` and `/api/impact`: build, protect, teach,
  and serve contributions, reviewer verification, logarithmic reach, a quality
  floor, diminishing repeats, decay for unused work, a Legacy Score, a Meaning
  Index, stewardship bands, and a self-view legacy class. There is no learner
  ranking endpoint.
- Added values-based recognition at `/api/recognition` and the **Your Impact**
  board: earned awards, clue-only secret achievements, sealed mythic awards, a
  rotating whisper, an idempotent rule engine, and audited manual awards with an
  evidence reference. Recognition never changes the Legacy Score. Earned awards
  present as historical markers, grouped by tradition.
- Added the Living Archive at `GET /api/archive/me`: traditions are inferred from
  verified contribution, never selected. The archive stays undetermined until
  there is breadth, returns narrative notes and counts rather than percentages,
  and never changes a score or permission. Removed the tradition selector from
  the journey page and replaced it with the observed archive.
- Added standalone certification practice at `/practice` and `/api/practice`:
  timed mock exams, domain drills, per-question option shuffling, a server-held
  answer key, spaced-repetition selection, attempt history, and per-domain
  accuracy. A practice pass is a study signal, not a credential.
- Added 30 original certification practice items across all nine pathways,
  concentrated on the thinnest domains, with public https references. The bank
  now carries 158 reviewed items.
- Added migration `0058_practice_sessions` with forced tenant RLS.
- Added the **Cyber Legacy** frame: the Age of Foundations, the First
  Generation, the eight traditions, and historical markers, linked from the
  programme docs and the learner manual.
- Added migrations `0055_learner_journeys`, `0056_impact_ledger`, and
  `0057_achievement_awards`, all tenant-scoped with forced RLS.
- Updated the i18n baseline for the new review surface, workbook answer page,
  journey, impact, recognition, and navigation entries.

### User manual and frameworks

- Updated the manual for 5.38.0: current install prerequisites, 215-lab and
  170-public counts, Authentik production identity, LTI 1.3 status, tenant
  isolation count, and the new evidence and workbook workflows.
- Added **Workbook Answers**, **Evidence Review**, and **External Skills
  Frameworks** pages to the manual navigation.
- Added the [SFIA 9 ingestion plan](docs/SFIA-9-INGESTION.md): licensing gate,
  proposed data model, mapping rules, review criteria, and the requirement for a
  licensed snapshot before any SFIA content or mapping is committed.
- Recorded that the SFIA **Personal Licence** does not permit product use,
  redistribution, or published mappings. The RDF converter repository's MIT
  licence covers the converter code, not the SFIA content. SFIA integration is
  blocked until a commercial or academic product licence is recorded.

## [5.38.0] - 2026-11-24

### Release 6 evidence ledger

- Added the append-only evidence ledger: `evidence_records`,
  `evidence_competencies`, and `evidence_reviews` (migration
  `0052_evidence_engine`).
- Added idempotent evidence creation with a rubric version, taxonomy
  competencies, artifact SHA-256, provenance, confidence, and visibility.
- Added instructor review decisions with per-criterion scores and a weighted
  result. Reviews are appended; evidence content remains immutable.
- Added tenant row-level security for the evidence tables, with child rows
  deriving their tenant from the parent evidence record.
- Added the evidence API: create, list, read, review queue, review, and
  competency evidence. Access is learner-, course-, or tenant-scoped.
- Added tests for idempotency, scope, scoring, queue filtering, validation, and
  append-only enforcement.

### Career affinity

- Added recency weighting to affinity ranking: practice in the last 365 days
  counts at full weight and older practice at half weight. Lifetime evidence
  remains visible, so a learner can change direction without losing history.
- Marked every affinity with growing or strong evidence as recommended, with a
  separate `primary` direction for the compact overview card. A multi-talented
  learner is no longer collapsed to one label.
- Removed course enrolment and advanced technical labs from the leadership
  affinity. Leadership now counts teaching and event success, so an active
  student is not misread as a programme lead.
- Added `recent_count` and `rank_count` to the affinity payload and used the
  weighted count in Career Atlas matching.

### OSINT canary lab

- Added the OSINT03 "Canary Tokens and Deception" chapter and lab 3.1
  "Noise in the Nest". The lab runs a synthetic public portal and canary
  console, records token hits, and asks the learner to separate a human
  navigation from link-preview, scanner, and uptime-monitor noise.
- Added the lab workbook, quiz, competency contract, tester manifest, and
  automated flag checks. The catalogue is now **215 labs**.

### Documentation

- Added a fresh-install requirements table and the `setup-range-server.sh`
  command near the top of the README, with the platform-only and post-install
  paths.

## [5.37.1] - 2026-11-23

### Deployment integrity

- Normalized `platform/labs` permissions during in-place deployment so the
  backend user (UID 10001) can read every lab file. Lab builds can leave
  root-owned or group-only files behind; the deploy script now runs
  `chmod -R a+rX` through the Docker group before rebuilding.
- Fixed the production software-integrity check reporting 208 of 214 labs as
  mismatches when the files were present but unreadable. The deployed content
  was unchanged; the backend could not read it.

## [5.37.0] - 2026-11-23

### Release 6 foundation

- Added the Admin **Learning → Quality** tab and
  `GET /api/admin/competency-coverage`: contract totals, reviewed and pending
  counts, per-track coverage, and the next 25 labs awaiting review.
- Added the competency-contract review queue, per-track review packets, and a
  structural validator for all 214 contracts (taxonomy ids, weight sums,
  evidence types, one contract per lab).
- Added a versioned rubric registry with `blue-team-timeline`,
  `vulnerability-report`, and `capstone-brief`, a loader, validation, and tests.
- Updated the i18n bare-string baseline for the Quality tab and documented the
  increase.

### Monitoring and operations

- Added the separate `deploy/monitoring` stack for `health.swocts.com`:
  Prometheus, Blackbox Exporter, Alertmanager, Pushgateway, Grafana, and an
  optional local `node_exporter`.
- Added provisioned Grafana dashboards, alert rules, private target files, and a
  per-host agent for Linux hosts.
- Added Authentik OIDC for the dashboard, a platform-admin policy binding, and
  Grafana role mapping.
- Wired Alertmanager to the existing platform SMTP settings with a private,
  gitignored config and Docker secret. Email delivery is verified.
- Added `scripts/deploy-inplace.sh` for the production `platform/` +
  `docker-compose.prod.yml` layout. It verifies the signed tag and supply-chain
  lock, takes a backup, tags rollback images, rebuilds the application and wiki,
  and verifies the deployed version.
- Added private, gitignored Prometheus target files so production addresses stay
  out of the public repository.

## [5.36.0] - 2026-11-23

### Security and deployment

- Removed the deprecated `X-XSS-Protection` header, scoped `frame-src` to the
  wiki origin, and added an nginx `rangebox_handshake` rate limit. The RangeBox
  WebSocket handshake now has an explicit budget instead of relying on headers.
- Scoped upload body limits to the routes that need them: lab import, workbook
  upload, instructor lab upload, report verification, user import, and restore.
  The default API limit is no longer lower than the backend's 10 MB default.
- `deploy-updates.sh` now fetches tags, proves the release key matches the
  pinned fingerprint, verifies the signed tag, checks out that tag, and only
  then runs the supply-chain check and applies the update. It refuses an
  unsigned `main` or ZIP update unless the development override is explicit.
- Install and update paths verify the Docker Compose download's SHA-256 before
  installing it. The host-script threat model and review checklist are in
  `docs/HOST-SCRIPT-SECURITY.md`.
- Backup snapshots are forced to directory mode `700` and file mode `600`;
  download and delete require recent re-authentication. The local plaintext
  decision, encrypted-volume requirement, and offsite GPG path are recorded in
  `docs/BACKUP-SECURITY.md`.
- `monitor-deployment.sh` supports an external dead-man switch and failure ping.
  `deploy/systemd/ocr-monitor.service` and `.timer` run the deep host checks,
  while `docs/OPERATIONS-MONITORING.md` defines the external uptime check and
  the host-down test.

### Labs and curriculum

- Reworked the Ping, Multiple Port Discovery, and OT workbook pages with the
  RangeBox/VPN access diagram, directional clipboard labels, target chips, and
  device inventories. The fictional company is consistently **Trailline**.
- Added `scripts/check-lab-freshness.py` and `scripts/select-lab-canary.py`.
  Quality fails on missing or stale reviews, and the weekly harness now covers a
  deterministic 20% canary so the whole fleet is exercised every five weeks.
- Catalogue counts remain **214 labs**, **204 workbook-mapped**, and **13
  tracks**. The generated manifest, contracts, outcomes, and coverage files were
  regenerated. The Cloud IAM lab is deferred to 5.37.0; it is not part of this
  release.

### Instructor analytics and reporting

- Added a shared period control with a dynamic default of **7 days** across the
  instructor dashboard, My Exercises, Reports & Analytics, and Learning
  Analytics.
- Added projections to the learning, activity, and Pulse charts, a live
  freshness/error state, per-period activity columns, and export metadata. A
  slow or empty feed is now visible instead of silently rendering zero.

### Admin, localization, and policy

- Split the largest admin panels with `defineAsyncComponent`; the Admin chunk
  dropped from roughly 396 KB to 286 KB. Added a 600 KB per-chunk / 200 KB entry
  bundle gate.
- Added the Vue bare-string budget gate at **4,943** strings, documented the
  English-first release and the Release 6.5 localization wave, and added
  `X-Error-Code` headers for migrated API errors.
- Added the Windows artifact policy and legal notice: institutions supply
  licensed media, and the repository ships no ISOs, images, or activation keys.
- Cloudflare DDNS settings are deferred to **5.37.0**. The supported 5.36.0
  path remains the firewall DDNS client or the `deploy/cloudflare-ddns`
  container.

## [5.35.0] - 2026-11-22

### Production identity

- Added the production Authentik stack and public OIDC provider, with learner
  and instructor login verification and correct group-to-role mapping.
- Normalized ID-token issuer validation for providers that sign a trailing
  slash, while keeping signature, audience, nonce, and algorithm checks.
- Local password login remains independent of `sso_enabled`; the break-glass
  administrator path is unchanged.

### Agentic AI capstone and DFIR

- Added `ai-2-2-multi-agent-privilege-escalation`, a two-service intake and
  audit-vault capstone with a workbook, CTF template, investigation evidence,
  and a remediation rubric. The catalogue is now 214 labs and 204 workbook
  pages.
- Added `DFIR-13 Enterprise Endpoint Hunting with Velociraptor`, including a
  synthetic hunt dataset, VQL/artifact objectives, custody requirements, and a
  peer-reviewed report requirement.

### Metadata, DLP, and policy

- Added `POST /scan` and `POST /scan-and-decide` to the context service, with
  detectors for private/public addresses, internal hosts, cloud metadata
  endpoints, assessment answer keys, and secret assignments.
- Added OPA rules for secret material, answer-key publication, unsafe
  publication, and infrastructure-metadata export.
- Added OpenDiscoveryEngine publication detectors and OpenGRC `PUB-001` through
  `PUB-004` classifications, policies, and `PublicationDlpSeeder`.
- Documented the ecosystem roles for DefectDojo, Steampipe/Powerpipe, Cloud
  Custodian, Sigstore, OpenMetadata, OPA, and Velociraptor, including the
  observation/decision/enforcement boundaries.

### Publication privacy

- Added `scripts/audit-publication.py`, the publication metadata policy, and the
  Quality CI gate. The audit indexes all lab flags and fails on answer keys or
  real infrastructure metadata in public files.
- Redacted real addresses, hostnames, deployment accounts, and answer keys from
  docs, workbooks, lab READMEs, generated manifests, tests, templates, and the
  CTF pack.
- Test manifests now store `{flag}` and `lab_harness.py` resolves it from
  `lab.yaml`; the public contract no longer contains answer keys.
- Deployment defaults bind to loopback or `*.example.com`; seed scripts require
  explicit origins and fail closed without them.
- Added proposed automotive/aerospace and drone MAVLink pathway designs.

### Fixes

- `status-dashboard.py` now requires `OCR_STATUS_PROD_URL` / `OCR_STATUS_DEV_URL`
  or a config file instead of a built-in deployment address.
- `setup-sso.py`, `seed_lti.py`, and `seed_lti.sh` require an explicit origin.
- Restored safe certificate filenames and loopback defaults in the Moodle seed
  and trust scripts.

## [5.34.0] - 2026-11-22

### Non-human identity lab

- Added `identity-1-3-nhi-oauth-abuse`: TrailGuard's debug logs leak an
  `svc-trailguard-bot` bearer token, and the internal audit API trusts it. The
  learner finds the token, reads the Trailline audit exceptions, and maps the
  missing redaction, scope, workload-binding, and rotation controls.
- Added the **Non-Human Identity** exercise to `IAM01` with workbook
  walkthrough, review questions, four automated checks, and a `nhi` mock mode in
  the identity target.
- Regenerated competency contracts, outcomes, coverage, NICE mappings, integrity
  manifest, and the signed supply-chain lock. The catalogue is now 213 labs.

## [5.33.0] - 2026-11-22

### Trailline universe and agentic AI lab

- Established the **Trailline Security & GRC** fictional organisation as the
  shared setting for the Release 6 AI, identity, and GRC exercises. The
  [Trailline universe](../Workbook/TRAILLINE-UNIVERSE.md) page defines the
  domains, personas, data classes, and recurring service identity.
- Refactored `AI01` (prompt injection, jailbreak policy bypass, and indirect
  injection) to the TrailGuard AI / Trailline setting so the stream has one
  cast and one data model.
- Added `AI02: Agentic AI Security` and lab
  `ai-2-1-agent-hijacking`: a poisoned Trailline vendor report causes TrailGuard
  AI to call an audit-export tool through `svc-trailguard-bot`. The lab
  includes a workbook chapter, three automated checks, and the deterministic
  `agent_hijack` mock mode.
- Added a provisional NICE mapping for the new lab, regenerated competency
  contracts and outcomes, and refreshed the curriculum, framework, coverage,
  and workbook navigation documents. The lab count is now 212.

## [5.32.1] - 2026-11-22

### Usage tracker

- The admin QR generator is served at `/api/usage/admin/qr` instead of a
  `.png` path. The frontend static-file rule intercepted the dotted path before
  the API proxy, so the image request returned the SPA 404. The response is
  still `image/png`.

## [5.32.0] - 2026-11-22

### Usage tracker and registration attribution

- Registration records a normalized source and campaign from `?src=` /
  `?utm_source=` and `?campaign=` / `?utm_campaign=`. Known sources are GDG,
  LinkedIn, SWOCTS, and direct; unfamiliar values are sanitized and kept.
- Added tracked QR landing links (`/api/public/qr/<source>`) that record a scan
  before redirecting to registration, plus an admin QR generator.
- Added the public usage tracker at `/usage`: daily registrations, QR scans, and
  lab completions; week-over-week cards; source and campaign breakdowns; top
  movers; latest aggregate activity; searchable lab telemetry; and JSON/CSV
  exports.
- Added the admin detail at `/admin/usage` with exact counts, source/campaign
  QR generation, and a labs CSV export.
- Public data never includes learner identities. Source and per-lab learner
  counts below the configured cohort threshold are suppressed.
- Migration `0051_registration_attribution` adds the source and campaign
  columns and the source index.

## [5.31.0] - 2026-11-22

### Cyber DNA v3 learner UI

- Added a **Career affinity** tab to the profile for learner accounts. It shows
  the affinity gate with text progress, pathway cards with score components and
  next steps, competency evidence, behavior signals, and the voluntary-interest
  vector.
- Consent-required, role-scoped, feature-disabled, loading, empty, and error
  states are handled explicitly. The tab is hidden for instructor and admin
  roles, which do not carry the learner-scoped `career_affinity.view.self`
  permission.
- Clarified the affinity explanation: evidence coverage and practitioner-level
  coverage are now separate statements, so "0% at practitioner level" no longer
  reads as "no evidence".
- Added `app/scripts/seed_dna_fixtures.py` for development: it creates a
  synthetic above-gate learner and grants consent only to that fixture and to
  the existing demo learner, then backfills through the consent-aware adapter.

## [5.30.2] - 2026-11-22

### Cyber DNA consent

- The completion backfill now applies the same consent gate as the live
  completion path. A completion that predates a revocation can no longer
  recreate evidence after the purge. The production backfill had bypassed this
  check; the rows written for learners without granted consent were removed and
  the backfill was re-run against consenting learners only.

### Moodle LTI networking

- Production Moodle's `curlsecurityblockedhosts` is narrowed from a blanket
  `172.16.0.0/12` omission to the default private ranges plus a carve-out that
  admits only the NPM address `<npm-host-ip>`. The tool JWKS fetch was verified
  through Moodle's own cURL wrapper, and other private targets are rejected.
  The dev-only seed path keeps its explicit private-URL relaxation.

### Deployment tooling

- Added `scripts/tag-release-images.sh`, which tags the images used by running
  platform containers before a rebuild. Docker's containerd image store can
  collect the replaced image during a build even while its container is
  running, which left the 5.30.0 deployment without a pre-release rollback tag.

## [5.30.1] - 2026-11-22

### LTI launches no longer depend on the SSO switch

- The one-time ticket exchange accepts a ticket that was already issued when
  the deployment-wide SSO switch is off. Disabling SSO still hides the provider
  list and rejects new provider logins, but it no longer blocks LTI launches,
  which use the same exchange. This removes the pilot-only requirement to leave
  `sso_enabled=true` on a local-login deployment.

## [5.30.0] - 2026-11-22

### Pilot feedback fixes

- RangeBox clipboard now works across the embedded iframe: the SPA, LTI, and
  KasmVNC responses allow `clipboard-read`/`clipboard-write`, and the existing
  iframe `allow` attribute can take effect. Browsers still prompt for clipboard
  access on first use.
- Workspace splitters use pointer capture and release on blur, so dragging the
  desktop/workbook dividers no longer sticks when the pointer crosses the
  RangeBox iframe.
- Stopping an exercise now shows a full-panel stopping state while the desktop
  and lab are released. A stopped RangeBox reports "This desktop has been
  stopped" instead of freezing silently.
- The exercise details pane collapses objectives, ATT&CK mappings, hostnames,
  the workbook link, and the review request behind disclosures, and clamps long
  scenarios. The flag, network targets, and hints stay visible.
- Wrong-flag feedback now points at look-alike characters (`0/o`, `1/l/i`,
  `3/e`, `5/s`, `7/t`) when a near-miss would otherwise match, which addresses
  the common manual-transcription failures seen in the pilot.
- Added Safari-style fallbacks for `100dvh` and prefixed `backdrop-filter`.
- Instructor stats aggregate assignment completions in one query instead of an
  assignment × learner nested loop.
- Workbook cards now open the workbook page for the exercise the learner is
  currently on in that track (a running session wins), or the first exercise
  when they have not started.

### Self-service password reset

- Added `POST /api/auth/forgot-password` and `POST /api/auth/reset-password`.
  The emailed link is a 30-minute, purpose-scoped token bound to the current
  password hash, so it stops working after any password change. Requests are
  rate-limited, the response never reveals whether an address exists, and SSO-only
  accounts are skipped.
- Reset mail is a configurable template (`mail_template_password_reset_*`) with
  its own notification preference. A successful reset unlocks the account,
  clears a forced change, and revokes every existing session.
- The login form now has a **Forgot password?** link with dedicated request and
  new-password pages.

### Tools drawer

- The ATT&CK Navigator and other tools now toggle from the sidebar, show a
  labelled **Close** action, and close automatically when the route changes. The
  panel footer explains the exit, which matters because Escape inside a
  cross-origin iframe is delivered to the frame rather than the platform.

### Career target

- Added a target-role switcher to the student dashboard and the profile header so
  learners can change their career goal without opening the portfolio tab. The
  choice still drives readiness, gap analysis, and aligned evidence.

### Privacy and age defaults

- New accounts now start private: public scoreboards, public certificate
  verification, and optional account email are opt-in. Minor accounts force
  scoreboards and public certificate verification off.
- Registration now collects a privacy-preserving age band instead of a single
  under-18 checkbox. Under-13 self-registration is blocked; an instructor must
  create an institution-managed account with a parental/guardian consent
  reference.
- SSO and LTI auto-provisioned accounts start private. A first-login privacy
  acknowledgement links to a new plain-language youth notice.
- The privacy notice, in-app privacy page, and student manual now correctly say
  Cyber DNA, Career GPS, and the professional portfolio are off until opted in.

### LTI 1.3

- A verified launch grant now opens the deep-linked course-only exercise even
  when the provisioned LMS user has no local course enrolment. The grant stays
  scoped to one user and one lab and does not bypass inactive, draft-owner, or
  minor/OSINT rules.
- The LTI platforms admin panel renders the saved NRPS roster as a minimum-field
  table instead of raw JSON.
- Added a screenshot-backed Moodle LTI 1.3 showcase and a launch-grant
  visibility regression test.
- LTI teacher launches now map the `membership#Instructor` role to the local
  instructor role. LMS administrators are not promoted.
- Added the production pilot readiness review covering public ingress, all 201
  workbook pages, 137 assets, 385 internal links, accounts, grade passback, and
  backups.
- The generated wiki serves a public empty sitemap for embedded workbook
  frames, removing the CORS/login console error without exposing page URLs.
- Moodle production HSTS is set at the Apache origin so it survives without an
  NPM admin change.
- Added the pilot event runbook: pre-flight checks, participant flow,
  troubleshooting, rollback, and the post-event cleanup list.
- Cloudflare DDNS is deployed and verified for the two public pilot records.

## [5.29.1] - 2026-11-21

### Backup compatibility

- Plain SQL backups now remove the PostgreSQL 17-only
  `SET transaction_timeout = 0;` line emitted by the newer pg_dump client.
  PostgreSQL 15 rejects that setting, so a restore with `ON_ERROR_STOP` could
  abort before loading any data. Existing backups remain readable; the rewrite
  is applied to new dumps.

## [5.29.0] - 2026-11-21

### Lab launch preflight

- When on-demand lab builds are disabled, an unbuilt lab is refused before a
  session is created. Students see a plain "still being prepared" message, and
  the exact `scripts/prebuild-labs.sh --lab <slug>` command is recorded for the
  admin health panel.
- The spawn-status fallback uses the same learner-facing message instead of a
  generic environment error.

### Analytics

- Added a shared ECharts wrapper and adopted it for the instructor pulse chart
  and course completion chart. Charts keep accessible data tables and load only
  in instructor-only chunks.

### Security and data handling

- Uploaded SQL dumps are validated before restore; `psql` runs as the migrator
  role with `-X` and `--no-psqlrc`.
- ZIP lab uploads reject symlinks, encrypted entries, duplicate paths,
  backslash/absolute paths, excessive entry counts, oversized entries, and
  suspicious compression ratios. Extraction is streamed and bounded.
- Refreshed Trivy waivers for the non-root backend and digest-pinned RangeBox.

### Content and contracts

- Added the 211th lab, regenerated competency contracts and outcomes, and
  refreshed the workbook coverage, API manual, data dictionary, and signed
  supply-chain lock.

## [5.27.3] - 2026-11-19

### Performance before HA

- Removed the blocking Peer Manager lookup from `/api/auth/me`, which nginx uses as the auth request target for every page and asset.
- Added a short TTL cache for Peer Manager peer lists and invalidated it on peer changes.
- Moved blocking admin session-health, user, stats, VPN, and activity routes to FastAPI's threadpool.
- Batched activity-log actor lookups and joined VPN config users instead of one query per row.
- Grouped analytics per-lab learning and first-attempt data in one pass instead of scanning all pairs per lab.
- Loaded only the lab columns needed by progress and catalogue views.
- Added indexes for achievements, lab sessions, assignments, assignment labs, and lab-completion trends.
- Served content-hashed Vite assets as immutable year-long cache entries and added SVG to gzip types.
- Deferred NICE coverage and curriculum loads to the Exercises tab and stopped repeating the modules request.
- Reduced the instructor dashboard poll from 15 s to 30 s and removed a duplicate profile VPN refresh.

## [5.27.2] - 2026-11-19

### Export downloads

- Fixed export/download buttons that revoked the object URL before the browser could start the download.
- Moved the instructor operations-report reason into an inline field instead of a blocking browser prompt.
- Applied the shared download helper to reports, admin activity/users/exercises/reports/backups, student and class reports, career profile, privacy data, portfolio, identity providers, VPN config, SBOM, and course reports.
- Added frontend tests for the shared download helper.

## [5.28.6] - 2026-11-20

### Admin signifiers and dialog behaviour

- New `v-modal-dialog` directive: every admin overlay now declares `role="dialog"` and `aria-modal`, wires `aria-labelledby` to its title, closes on Escape, moves focus inside on open, traps Tab, and restores focus on close.
- `ConfirmDialog` closes on Escape.
- Invite codes are a real copy button (`CopyCode.vue`) with a label, copy icon, and inline "Copied" confirmation instead of clickable text with no keyboard path.
- The exercise-tester "Report" badge is a `<button>` with an aria-label, so it is reachable and no longer reads as part of the row checkbox.
- Scan-warning headers no longer dismiss the whole list from a bare click; the `×` is a labelled button.
- The `scan-warnings` and tester badge styles were adjusted for native button rendering.

## [5.28.5] - 2026-11-20

### Network lab harness and topology fixes

- `scripts/lab_harness.py` expands `x-ocr-topology` before starting a lab: it allocates a free `/29` per link inside `10.128.0.0/9` and injects the node role, links, routes, flag, and training credentials. The five container-topology labs are now validated by the offline harness instead of failing right after start.
- `{target.NAME}` also resolves from `topology.nodes[].id` through its `ip_offset`, so a diagram id such as `webserver` reaches the `web-server` service.
- `topology-node`: new `fwctl` helper. The node keeps `no-new-privileges`; the root entrypoint serves a Unix socket that accepts only `show` and `apply <file under /srv/fw>`, so the firewall lab works without sudo or setuid.
- `network-12-1`: the traffic check now waits for an `ALLOW`/`DROPPED` line instead of cutting the monitor banner with `head`.
- `network-12-4`: applies its policy through `fwctl`; hints and workbook chapter updated.
- `network-12-6`: declares only the appliance SSH as an expected service.
- Generated the missing `ot-3-1-ics-pcap-forensics` manifest; all 211 labs now have a tester contract.

## [5.28.4] - 2026-11-20

### ICS lab test fix

- The TRITON workstation test now excludes the controller's listening port (`udp.srcport != 1502`), so it returns the engineering workstation (`192.168.1.88`) instead of the controller.
- Added the same guidance to the hints and case brief.

## [5.28.3] - 2026-11-20

### Startup and code hygiene

- `validate_settings()` no longer runs at import time; the application lifespan calls it at startup, so tooling can import `app.config` without a full deployment environment while the server still fails fast.
- Removed the UTF-8 BOM from `database.py` and switched to `sqlalchemy.orm.declarative_base`.
- Trimmed the trailing blank block in `labs.py`.

## [5.28.2] - 2026-11-20

### Admin request validation

- Impersonation launch, compose update, and stress-test start/cancel now take Pydantic models with length and range bounds instead of raw dictionaries.
- Removed the manual `request.json()` parsing from the impersonation launch path.

## [5.28.1] - 2026-11-20

### Admin follow-ups

- `GET /admin/users` no longer calls Peer Manager or writes `vpn_registered`; the dedicated `/vpn/sync` endpoint and scheduler own that refresh.
- Retention counts use one database round trip, and due courses are filtered in SQL instead of loading every course with a retention date.
- Restore and bulk-toggle endpoints take Pydantic request models with field limits.
- Remaining optional query parameters use `str | None`.
- Remaining admin error responses return generic messages and log the detail server-side.

## [5.28.0] - 2026-11-20

### New lab: ICS/OT PCAP forensics

- Added `ot-3-1-ics-pcap-forensics`, a fully offline lab built on 17 guided challenges from the MIT-licensed ICS-PCAP-Challenges range.
- Bundles 22 MB of redistributable captures: TRITON/TRISIS (BSD-3-Clause), Industroyer2 (CC BY 4.0), GOOSE false-data injection (CC BY 4.0), and the CISA ICSNPP test traces (BSD-3-Clause).
- Ships an SSH analyst workstation with tshark and the evidence, plus a guide service serving the trimmed challenge range. Includes the datasets' license notices and attribution.

### Admin reliability and safety

- Terminating one session or all sessions, stale-session reset, VPN resync, lab approve/reject/toggle, VPN peer removal, image/prune, backup/restore, and Docker maintenance endpoints now run in the threadpool instead of blocking the event loop during synchronous Docker work.
- Single-session termination now writes an audit record.
- Recent reauthentication is required for account erasure, database restore, terminate-all, and VPN peer removal.
- A database restore creates a safety snapshot first and refuses to overwrite if that snapshot fails.
- Lab compose is validated when an instructor creates or updates it, not only at spawn time.
- `impersonate/launch` is rate limited to 10/minute.

## [5.27.8] - 2026-11-20

### Lab readiness

- Corrected the Beginning Cybersecurity DevFest lab workbook path to the built chapter (`01_DevFest_Community_Portal`), removing the last dead workbook link found by `verify-lab-builds.sh`.
- Rebuilt the supply-chain lock and software-integrity manifest for the corrected lab content.

## [5.27.7] - 2026-11-20

### Request-path performance

- Mutating authenticated requests now decode the JWT once: the impersonation guard validates the signature and passes the payload to `get_current_user`, which performs the single revocation check with the request session.
- `get_current_user` publishes the authenticated user on `request.state` for downstream middleware.
- Wiki frame-ancestor and module-gate settings are cached briefly, removing a database session from every `/api/auth/me` and gated module request.
- Export labeling and security-event coverage reuse the authenticated user instead of resolving and decoding the token again.
- Lab spawn and standalone RangeBox launch are rate limited to 10/minute per user (IP fallback).

## [5.27.6] - 2026-11-20

### Security hardening

- Login now performs a dummy Argon2 verification for unknown and SSO-only usernames, removing the response-time oracle.
- Failed logins are throttled per (username, client IP) with exponential backoff. They no longer auto-lock the account globally, which removes the cross-IP lockout DoS; administrator locks still apply.
- Production startup fails closed when the integrity ledger, tenant RLS, database invariants, RBAC catalog, or security-event RLS cannot be installed.
- The SSO demo profile no longer ships a default LDAP administrator password and requires an explicit `LDAP_TLS` choice.
- Docker socket proxy `EXEC` is opt-in through `OCR_DOCKER_PROXY_EXEC`; production sets it to `1` because the exercise tester needs it.

## [5.27.5] - 2026-11-20

### WireGuard HA addressing

- Added `WG_SERVER_ADDRESS` (default `10.0.0.1`) so companion HA hosts can use distinct `wg0` addresses.
- Replaced the hardcoded server tunnel address in client configuration generation and the server-side GRETAP mirror.
- Added the server's `wg0` host route to the client `AllowedIPs` so the gretap mirror has a path through the tunnel.

## [5.27.4] - 2026-11-20

### Homepage knowledge check

- Added a **Take a quiz** action to the student dashboard hero. It deep-links into the optional knowledge check for the nearest visible, unfinished exercise that actually has a question bank, and is hidden when no quiz remains.
- Added `next_quiz` to the student dashboard payload so the UI does not have to guess which labs ship a `quiz.yaml`.

### Training lab content and operations

- Added synthetic scenario packs to the single-student and cohort Moodle courses.
- Added `docs/TRAINING-INSTRUCTOR-GUIDE.md` and `scripts/ecosystem_seed/reset_training_lab.sh`.
- Recorded the Fleet 4.95.0 enroll-secret panic as a known dev-only limitation.

## [Unreleased]

## [5.27.1] - 2026-11-19

### NICE review and training tooling

- Added a **Mark reviewed** action to the NICE coverage card in Admin > Exercises and `POST /api/nice/labs/{lab_id}/review` for provisional mappings that do not need edits.
- Added an **Open** action so a reviewer can inspect a lab and its mapping picker before approving.
- Added a dev-only Caddy TLS front for Moodle and verified an LTI 1.3 launch into the development range.
- Added Fleet administrator setup, Ralph migration and administrator setup, and a second OCR course for cross-course scope checks.
- Added Authentik training groups/users, Moodle capstone briefs, and privacy/auditor accounts.
- Recorded the verified role and cross-course access matrix in `docs/TRAINING-CAPSTONES.md`.
- Documented the OpenIAM fetch and its Swarm-based setup, which is intentionally not auto-started.
- Added `scripts/run-openiam-test-stack.sh` and `docs/OPENIAM-TEST-STACK.md` for a dedicated identity lab host.
- Added Moodle TLS validation to the training validator and recorded the results in `docs/TRAINING-VALIDATION.md`.

This is a patch release for the production NICE review action; the training-stack changes are development-only and are not deployed to production.

## [5.27.0] - 2026-11-19

### NICE lab coverage and manual navigation

- Added provisional NICE v2.2.0 mappings for all 210 repository labs, generated from competency and category policy.
- Added `lab_nice_metadata` for review status, provenance, confidence, and reviewer.
- Added `GET /api/nice/coverage`, the provisional review queue, and `POST /api/nice/labs/seed`.
- Added NICE coverage status and a seed action to Admin > Exercises.
- Rebuilt the user manual with the full manual stylesheet and fixed the navigation rail/TOC scrolling and accent border at the page bottom.
- Added NAPALM, Open vSwitch, Mininet, Cilium/Hubble, Calico, Istio, self-hosted GitLab CI, SonarQube, OWASP Dependency-Check, and ScanCode Toolkit to the planned network and platform tracks.
- Added Nikto web-server scanning, OWASP ZAP web scanning, Lynis host hardening, and Fail2Ban host defense to the vulnerability-management and SOC tracks.

### Ecosystem tooling and dev-only training stack

- Added `docs/ECOSYSTEM-TOOLING-MAP.md` and the `ecosystem-tooling-and-reporting` skill, copied into OpenGRC, OpenDetectionEngine, and OpenEMR.
- Added project integration notes for OpenGRC, OpenDetectionEngine/OpenDLP, and OpenEMR/DRButler.
- Added `deploy/ecosystem-test/`, a dev-only compose stack with Moodle, Authentik, NetBox, Ralph, and Fleet, all bound to loopback by default.
- Added fake-data seeders for Moodle courses, cohorts, staff, and learners and for a synthetic NetBox inventory.
- Added a validator that refuses to run when `OCR_ENV` is production or prod, and documented the training ecosystem in `docs/TRAINING-ECOSYSTEM.md`.
- The training stack never receives production credentials, identity providers, or records.

## [5.26.0] - 2026-11-19

### Course staff and governance dashboards

- Added `course_staff` for mentor, teaching-assistant, and co-instructor course assignments, with tenant RLS and erasure cleanup.
- Report scope now reads course-staff assignments instead of requiring course ownership for mentor and teaching-assistant roles.
- Added privacy-office dashboard endpoints and page: aggregate learners, minors, consent, retention, erasure, report access, data inventory, and classification evidence.
- Added auditor dashboard endpoints and page: report manifests, report access, integrity ledger, security events, retention, erasure, certificates, and review evidence.
- Governance views are role-restricted and audited with `GOVERNANCE_VIEWED`.
- Added a `/governance` route and sidebar entry for privacy officers, auditors, institution administrators, and administrators.
- Added course-staff management to Admin > Courses > Manage.
- Extended the planned network and platform tracks with NAPALM automation, Oxidized configuration backup, Open vSwitch and Mininet virtual networks, Cilium eBPF networking, security, and Hubble observability, Calico network policy and eBPF comparison, Istio service mesh, self-hosted GitLab CI, and a SonarQube quality gate.

## [5.25.0] - 2026-11-19

### Report access policy and privacy labels

- Added a single report-to-role access policy for course reports.
- Added `403` enforcement, catalog filtering, and `REPORT_VIEWED`, `REPORT_EXPORTED`, and `REPORT_ACCESS_DENIED` audit events.
- Added small-cell suppression for aggregate exercise rows and a `suppressed` column in CSV exports.
- Added report purpose, owner, audience, retention, and expiry headers; manifests now carry `expires_at`.
- Added CSV purpose/owner/audience/retention comment rows.
- Added institution-defined classification framework references for export labels; labels are no longer treated as a universal standard.
- Added privacy, auditor, mentor, teaching-assistant, and institution-administrator roles to the assignable role list.

## [5.24.2] - 2026-11-19

### Readiness migration fix for the production jump

- Made `0044_readiness_case_owner` idempotent when startup `create_all` has already added `owner_id`, `priority`, the owner foreign key, or the index.
- Validated the full `0043 -> 0044 -> 0045` upgrade on a database with the current ORM schema already created.
- This allows production to move directly from `0043` to the current head without a duplicate-column or duplicate-constraint rollback.

## [5.24.1] - 2026-11-19

### Schema migration fix

- Made `0045_nice_framework` idempotent when `create_all` has already created the NICE tables during startup.
- The migration now inspects each table before creating it, so existing installs stamp the correct Alembic head without a `DuplicateTable` rollback.
- Added a migration regression check against a database that already contains the NICE tables at `0044`.

## [5.24.0] - 2026-11-19

### NICE Framework ingestion and curriculum scaffold

- Added NICE Framework v2.2.0 ingestion from the official NIST JSON, with a bundled compressed snapshot for first boot and offline installs.
- Added `nice_components`, `nice_links`, `nice_framework_meta`, and `lab_nice_components`, plus the `0045_nice_framework` migration.
- Added instructor component search, lab mapping, admin refresh, and a NICE status endpoint.
- Added a NICE mapping picker to the exercise create and edit forms. Selections are validated against the installed component catalogue.
- Add the IAM, Vulnerability Management, Security Operations, Platform Engineering, and Network Engineering tracks to the curriculum manifest with NICE v2.2.0 role alignment and a content lifecycle.
- Added OpenIAM to the IAM governance sequence, the network engineering identity integration chapter, and the 2027 track build order.
- Recorded ADR 0006: Authentik is the operational SSO platform, Keycloak is the advanced enterprise-IAM lab, and OpenIAM is the identity-governance lab.

## [5.23.0] - 2026-11-19

### Live community events calendar

- The events page now fetches the public SWOCTS Hub calendar instead of relying only on a saved event list.
- The backend parses the public iCalendar feed, expands recurrences, handles all-day events and folded lines, strips HTML from descriptions, and caches the result for 15 minutes.
- The endpoint falls back to the last cached copy when the feed is unavailable, and the frontend keeps saved events as a final fallback.
- Added `GET /api/public/community-events` and `OCR_SWOCTS_CALENDAR_ID`.
- Hardened the feed reader with a 5 MB body cap, a recurrence-frequency allowlist, per-event and total event caps, and a short failure backoff. A malformed event is skipped instead of dropping the feed.
- Production configuration now rejects a `BACKUP_DATABASE_URL` that reuses the RLS-constrained runtime role.
- Added parser, endpoint, component, and merge tests, plus the community calendar operations note.

## [5.22.0] - 2026-11-19

### Readiness calibration outcomes

- Added an instructor review of the provisional band: confirmed, partly confirmed, not confirmed, or needs more context.
- Added calibration counts, review coverage, agreement by reviewed band, and a recent-review table.
- Added a band-changed signal when the learner's band no longer matches the band that was reviewed.
- Added `band` to the readiness note request and stored the reviewed band with the note.
- Regenerated the API manual.

## [5.21.0] - 2026-11-19

### Readiness case ownership and follow-ups

- Added an open/closed case per learner with an owner, priority, and next follow-up date.
- Added a Follow-ups view with overdue, due-soon, unassigned, and closed counts.
- Added case summaries to the calibration view.
- Preserved support records when an instructor account is erased; author and owner links are nulled instead.
- Fixed admin database snapshots to dump with a `BYPASSRLS` identity instead of the RLS-constrained runtime role. `BACKUP_DATABASE_URL` is preferred, then `MIGRATOR_DATABASE_URL`, then `DATABASE_URL`.
- Added migration `0044_readiness_case_owner`.

## [5.20.0] - 2026-11-19

### Readiness calibration workflow

- Added context flags, support actions, flag acknowledgements, snoozes, and dismissals to the instructor readiness queue.
- Added calibration evidence: band distribution, flags, actions, outcomes, flag states, and lab reviews.
- Added lab-health review records with finding, action, and outcome.
- Added append-only readiness tables with tenant RLS and learner erasure cleanup.
- Updated the data dictionary and tenant-isolation inventory.

## [5.19.0] - 2026-11-19

### Instructor readiness dashboard

- Added a pilot **Readiness and lab health** panel to the instructor dashboard.
- The support queue shows a provisional CWRS, band, confidence, component risk,
  flags, and on-demand capability detail for one course.
- Lab health separates degraded, warning, no-data, and healthy labs and hides
  healthy labs by default.
- Under-18 learners remain excluded from the course cohort view, and every score
  is labelled provisional pending calibration.

## [5.18.0] - 2026-11-19

### Account email and notifications

- Added **Admin → Settings → Notifications** with platform-wide controls for
  registration, approval, rejection, and username-reminder email.
- Added **Admin → Settings → Email templates** for editable subjects and bodies,
  placeholder help, and built-in defaults.
- Pending accounts now receive an email when an administrator approves or
  rejects them.
- Registration and reminder email respect the notification preferences.
- Email rendering uses escaped text and lazy PDF assets where relevant.

### Career direction and learner evidence

- Added an eight-question **Career direction check** to the learner profile,
  scored across discovery, construction, operations, and people clusters.
- Expanded the certification question bank from **81 to 128** questions across
  nine pathways.
- Added collection achievements for AI, identity, OT, malware, Metasploit,
  Grade 9 foundations, all digital-forensics labs, and OSINT.
- Hardened collection awards so a missing lab cannot silently shorten a badge.

### Simulated cloud range

- Added a local **simulated cloud** reference stack: Keycloak, OpenLDAP, MinIO,
  Vault, OpenSearch, Dashboards, n8n, optional LocalStack, Azurite, and Wazuh.
- Added OpenTofu examples validated with OpenTofu 1.9.0, Kubernetes RBAC and
  network-policy labs, Sigma rules, a posture scanner, and four incident labs.
- Added the workforce readiness, job matching, transcript, CWRS, LDV,
  competency matrix, lab health, multi-student, AI governance, supply-chain,
  and progressive-disclosure design notes.

### Manuals, workbooks, and RangeBox

- Redesigned the user-manual navigation rail and footer.
- Replaced the manual/workbook PDF button with an export menu: PDF, print,
  Word, HTML, and copy link.
- Lazy-loaded the PDF library so it downloads only when PDF export is chosen.
- Fixed the workspace divider so it stops at the workbook boundary.
- Hardened native fullscreen with a focus-mode fallback and explicit
  `Permissions-Policy`.
- Fixed the deployment monitor's semantic-version check.
- Fixed a multi-worker startup race when seeding new platform settings.

### Validation

- Backend targeted suites pass; frontend lint and production build pass.
- MkDocs manual and workbook builds pass.
- OpenTofu `fmt`, `init`, and `validate` pass.
- Simulated-cloud Compose configuration validates.
- Manual export menu tested in Edge at desktop and mobile widths with no
  console errors or mobile overflow.

## [5.17.7] - 2026-11-17

### Course management

- Fixed the admin course-management dead end: **Manage** now opens the
  Instructor Panel course workspace directly at the selected course, where the
  working **Enroll Students** flow lives. The learner-facing course page remains
  a separate view.
- The admin panel now says **Manage students** and **View course page** instead
  of sending administrators to a page with no enrollment controls.
- Verified from the admin path: the selected course opens, the enrollable-user
  list loads, and enrollment returns **1 student enrolled**.

### Exercise review status

- Added a **Review** column to Admin > Exercises. It shows the competency
  contract state (`Reviewed`, `Pathway`, `Baseline`, `Pending`, `Unmapped`),
  with content version, review date, and flag presence in the tooltip.
- This is a review-record indicator, not a live harness result. A separate
  **Run exercise tester** action remains available per exercise.

### Validation

- 8/8 Playwright checks for admin course navigation and enrollment.
- 25 review badges render on the exercises page.
- Backend curriculum admin tests pass; frontend lint and production build pass.

## [5.17.6] - 2026-11-17

### Production settings UX

- **Run ceiling test** now checks the production ticket gate before the
  confirmation prompt. With no ticket, it shows an inline hint beside the
  RangeBox capacity card, highlights Production change control, scrolls it into
  view, and focuses the missing ticket or reason field. A valid ticket and
  reason show the normal confirmation.
- The inline hint is visible on load in production, so the requirement is
  discoverable before the operator clicks the test.
- Added a regression test for the full gate, and verified the production
  presentation on dev with **16/16** Playwright checks at desktop and mobile
  widths.

### Workbook and achievements

- Added the required **Analysis Questions** section to all 19 level-11 pathway
  workbook pages.
- Added two range-wide completion badges: **Directory Pathfinder**
  (`ad_pathfinder`, all nine Active Directory exercises) and **AppSec Architect**
  (`appsec_architect`, all ten Modern Application Security exercises). Both are
  in the achievement catalogue, the manual, and a regression test.
- Clarified the lab counts: **210** registered labs, of which **170** are in the
  public catalogue and **40** are course-scoped. The student dashboard correctly
  shows 170.

### Manual and evidence

- Refreshed **52** manual screenshots from dev with Privacy Mode explicitly on
  for admin and instructor captures. Replaced the stale locked-accounts image
  and populated the pending and locked states with synthetic demo accounts.
- Recorded the demo-account workflow and the `UI_MANUAL_PRIVACY=1` requirement
  in `docs/MANUAL-SCREENSHOTS.md`.

### Validation

- Backend: **909 passed** on a clean PostgreSQL database.
- Frontend: lint, tests, and production build pass.
- Links, document assets, workbook coverage, lab metadata, quiz banks, and the
  security-delta review pass.
- The previous full-suite errors were test-database contamination (duplicate
  track slugs); a clean schema run passes.

## [5.17.5] - 2026-11-16

### Documentation and repository cleanup

- Added the documentation skill, a documentation index, category hubs
  (`architecture`, `operations`, `curriculum`, `security`, `integrations`,
  `compliance`), an archive index, `CODEOWNERS`, `SUPPORT.md`, and `PRIVACY.md`.
- Archived completed cutover, upgrade, Release 4, and Wave records; merged the
  repository-move record into the cutover record; removed one unreferenced
  screenshot.
- Reconciled current-state values: **210 labs, 182 workbook-mapped, 13 tracks,
  Python 3.13, 25 tenant-RLS tables, 5.17.5**. Labelled the AI agentic, API,
  Juice Shop, and OWASP plan documents as plan or partly implemented.
- Added curriculum drift, MkDocs governance, repository hygiene, and
  open-source readiness reports.
- Audited the manual screenshots: they use synthetic data and contain no real
  learner data. A refresh to the current build is pending demo credentials.

### Security and input validation

- Bounded and log-sanitised the login form: oversized input and control
  characters are rejected with the same generic error as a wrong password.
- Added `maxlength` and correct `autocomplete` to every password prompt.
- Added regression tests for login, re-authentication, change-password, account
  deletion, admin password reset, MFA disable, and the production cutover gate.
  Each accepts the correct password and rejects a wrong one, plus oversized,
  control-character, and injection-shaped input.

### Validation

- Backend: **908 passed** on a clean PostgreSQL database.
- Frontend: **6 passed**; build passed; lint 0 errors.
- Labs: **210** with **0 failed checks**; manifests, contracts, outcomes, links,
  assets, API manual, metadata, licences, and strict MkDocs build pass.

## [5.17.4] - 2026-11-16

### Fixed

- **Lab discovery skipped new levels.** The CLI discovery script now creates
  missing tracks and levels before scanning (the admin route already did). An
  existing install therefore registers the level-11 Active Directory and modern
  application-security labs instead of silently skipping them.
- The seed curriculum defines level 11 for the `windows` and `web` tracks, so a
  fresh install has the structure before discovery runs.
- Discovery reads `lab.yaml` and compose files as UTF-8, so a non-UTF-8 host
  locale no longer skips the pre-existing `network-1-2-http-traffic-analysis`
  lab.
- Added a regression test that asserts the seeded curriculum covers both
  level-11 pathways.

## [5.17.3] - 2026-11-16

### Tenant isolation

- Migration `0041_tenant_rls_legacy` extends forced PostgreSQL row-level
  security to 16 legacy learner-owned tables: `flag_attempts`,
  `review_requests`, `survey_responses`, `user_accommodations`,
  `accommodation_events`, `exercise_quiz_attempts`, `exercise_quiz_feedback`,
  `exercise_reactions`, `exercise_pulse_surveys`, `course_feedback`,
  `course_completion_resets`, `course_cohort_members`, `quiz_attempts`,
  `open_badge_credentials`, `lti_scores`, and `activity_events`.
- Enforced tenant tables: **25**. Each has a derived `institution_id`, a trigger,
  forced RLS, and select/insert/update/delete policies. The tenant migration now
  skips tables that do not exist yet at an earlier revision, so a fresh database
  upgrades cleanly.
- New regression tests assert the column, forced RLS, and four policies on every
  table and probe two newly migrated tables across two institutions.
- Authentication, secret, consent, platform-operation, and shared-definition
  tables are classified in `docs/TENANT-ISOLATION-STATUS.md` rather than
  force-scoped.

### Curriculum

- Implemented all 19 pathway labs: 9 Active Directory (`windows-11-*`) and 10
  modern application-security (`web-11-*`) exercises.
- Every new lab has a `lab.yaml`, a runnable container definition, a competency
  contract, and a tester manifest. AD labs use the proven OpenLDAP base; the
  appsec labs use a small Flask service with one mode per exercise.
- Lab counts are **210 definitions, 210 tester manifests, 210 contracts, 182
  workbook-mapped**; `docs/COUNTS.md` is the source of truth.

## [5.17.2] - 2026-11-16

### Fixed

- **Re-authentication dialog request path.** The dialog posted to
  `/api/auth/reauth` through an HTTP client whose base URL is already `/api`,
  so the request went to `/api/api/auth/reauth` and returned `404 Not Found`.
  This blocked every re-authentication-gated action, including the production
  cutover, account export, role changes, and consent revocation. The dialog now
  posts to `/auth/reauth`. The regression test asserts the corrected path.

### Operations

- Production completed the one-way cutover on 16 November 2026 under ticket
  `123456`, approved by Robert Chaykoski. Deployment mode and data collection
  mode are `production`, settings changes require a ticket, and the cutover
  evidence hash is recorded in the deployment statement.

## [5.17.1] - 2026-11-16

### Release hardening

- **Fail-closed authorization:** production Compose sets `OCR_AUTHZ_STRICT=1`;
  the backend refuses production startup when a protected route lacks an
  authorization dependency.
- **Explicit production configuration:** `ENVIRONMENT` is validated, and an
  `OCR_DEPLOYMENT_MODE=production` intent with a non-production environment
  fails startup.
- **WireGuard key requirement:** production and VPN-enabled deployments now
  refuse startup without `WG_ENCRYPTION_KEY`. The old warning was not enough.
- **Opt-in profiling:** Cyber DNA, Career GPS, and the professional portfolio
  now default to **not granted**. A learner must opt in before those surfaces
  process or display derived data.
- **Lab outcomes contract:** `platform/backend/app/data/lab-outcomes.yaml`
  gives every lab skills earned, competencies proven, knowledge domains,
  evidence artifacts, and a confidence score.
- **API manual:** the user manual now includes a generated, complete API
  reference from the OpenAPI schema.
- **Code of Conduct:** added a formal policy with lab-safety, privacy,
  minor-safety, reporting, enforcement, and appeal procedures.
- **Release and governance documents:** added the production deployment
  statement, validation report, backup/restore test, topology and sizing guide,
  contributor/branch inventory, tenant-isolation status, and independent-testing
  status. Lab counts are now reconciled in `docs/COUNTS.md`.
- **New pathways:** added the Active Directory attack/remediation pathway and
  the modern application-security pathway (API, GraphQL, JWT, OAuth, DevSecOps,
  containers, Kubernetes, supply chain).

## [5.17.0] - 2026-11-16

### Release 5.17 highlights

- **Admin release status** — admin-only comparison with the latest GitHub
  release or semantic tag, a dashboard update banner, and a System health panel
  with installed/latest versions, release notes, backup/build/migrate/verify
  commands, runbook links, and the rollback note. The check is cached, works
  offline with a stale result, and never deploys anything by itself.
- **RBAC/PBAC editing** — the Security → Roles tab now edits explicit
  Allow/Deny grants with a required reason, shows Adds/Denies/Unchanged before
  saving, and records the reason in the security event. The Moves, Adds,
  Changes panel supports adding an expiring extra role, moving a primary role,
  and removing an extra role. Sensitive private permissions remain
  owner/share/break-glass only.
- **MITRE ATT&CK Navigator** — added to the Tools sidebar and active-lab panel
  as an allow-listed external tool with an exact-origin CSP frame allowance,
  sandbox, timeout, and new-tab fallback.
- **DFIR pathway** — expanded to twelve report-based modules, each requiring a
  short analyst finding plus an analyst report or reviewed evidence artifact;
  added the synthetic evidence pack, report template, and validator coverage.
- **External datasets and lab resources** — added a reviewed registry for
  Security Datasets (MIT), UNB CIC (citation required), Splunk attack_data
  (Apache-2.0), theZoo and vx-underground (reference-only live malware),
  PCAP-ATTACK (no licence), the Aman Hardikar forensics map, OpenCRE, OWASP
  API Security Top 10 2023, OWASP Top 10 2025, OWASP Agentic Skills Top 10,
  and the OWASP cheat sheets. A fetch script verifies pinned hashes; reference
  sources are never vendored.
- **OWASP validation and labs** — added one baseline for API, web, and agentic
  security with category status, platform controls, regression evidence, and
  ten-lab plans for each. Added the pinned OWASP Juice Shop lab application and
  API/web lab blueprints.
- **Detection and malware governance** — added the defensive detection pathway
  and the malware-lab inventory/isolation contract with no live samples in the
  public repository.

### Authentication lifecycle
- Added server-side `auth_sessions` and `refresh_tokens` (migration `0037`).
  Access JWTs carry a session id; sessions bind the tenant captured at login.
- Added opaque, hashed, rotating refresh tokens with reuse detection: replaying
  a rotated token revokes the whole family and session.
- Added `POST /api/auth/refresh`, `POST /api/auth/reauth`, real session listing,
  per-session revocation, and session-bound tenant checks.
- Added TOTP recovery-code lifecycle: 10 hashed codes by default, single-use,
  TTL-limited, regenerated as a set, cleared on disable/reset, with remaining
  count and expiry metadata.
- Added MFA brute-force throttling with a separate counter and lock from
  password lockout (`mfa_max_failed_attempts`, `mfa_lockout_minutes`).
- Added authorised MFA reset for lost authenticators: `mfa.reset` permission,
  operator password + MFA, written reason, tenant visibility, session/token
  revocation, and a `critical` event.
- Added forced reauthentication for privacy, role, MFA, break-glass,
  service-identity, session-revocation, and export operations. The SPA opens a
  reauthentication dialog on `X-Reauth-Required`.
- Added explicit Argon2id parameters (64 MiB, 3 iterations, 4 lanes, 32-byte
  hash, 16-byte salt) and a recurring rehash policy (`password_rehash_days`,
  `users.password_rehashed_at`, `auth.password_rehashed`).
- Updated the SPA to store refresh tokens, retry one request after a refresh,
  and clear refresh state on logout/session failure.
- Added `tests/test_auth_lifecycle.py` and `docs/AUTH-LIFECYCLE.md`.

### Tenant RLS, security operations, and service identities
- Added `institution_id` to `courses`, `course_enrollments`, `lab_sessions`,
  `lab_completions`, `achievements`, `learner_snapshots`,
  `portfolio_share_tokens`, `dna_evidence_records`, and `dna_snapshots`
  (migration `0035`). Triggers derive the tenant from the owner; clients cannot
  choose it.
- Enabled and forced PostgreSQL RLS on those tables. Authenticated requests use
  their tenant, unauthenticated requests see the default institution, and
  background jobs run as the system principal. Public certificate verification
  performs an explicit global lookup for its public fields.
- Added institution-admin scoping for user list/detail/create/update, statistics,
  course list/detail, activity log, course analytics, reports, and course audit
  views. Institution admins cannot promote an account to platform admin or move
  an account between institutions.
- Added the admin **Security** console: event summary and filters, break-glass
  request/approve/revoke/review, service-identity creation/revocation, and role
  catalog.
- Added a five-minute security-operations loop: stale break-glass expiry and
  deduplicated threshold alerts for repeated login failures, denied requests,
  export denials, and break-glass use.
- Added hashed, scoped service credentials with expiry, revocation, no password
  login, and per-request attribution (migration `0036`).
- JSON exports (`/api/auth/export`, identity provider export, career dossier,
  portfolio, and snapshots) now participate in data-label enforcement; routes
  may mark any JSON response with `X-OCR-Export`.
- Added `tests/test_tenant_rls.py`, `tests/test_service_identities.py`, and
  `tests/test_institution_admin.py`, plus JSON export and alert tests.

### Enforceable data labels
- Added institutional label schemes (custom JSON levels), path-based minimum
  classification, role/region ceilings, non-exportable levels, and
  Restricted-export blocking.
- Export authorization now requires `export.data`, the atomic permission for
  the effective label rank, and the institution's role/region ceiling.
- Added `GET /api/admin/data-labels/policy` to preview a decision and show
  warnings. Denied exports are recorded as security events.
- Documented the policy in `docs/DATA-LABELS.md`.

### Authorization Service and RBAC tables
- Replaced role-string checks on new/high-risk surfaces with
  `app.services.authorization.AuthorizationService`: RBAC + tenant + owner/share
  scope + learner consent + optional break-glass.
- Made `app/security/permissions.yaml` the authoritative reviewed catalog with
  sensitivity, scope, read-only, and break-glass metadata. Startup validates it;
  `python -m app.scripts.review_permissions --check` is the release gate.
- Added persisted `rbac_roles`, `rbac_permissions`, `rbac_role_permissions`, and
  expiring `rbac_user_roles` tables (migration `0034`). Seeding preserves an
  administrator's reviewed changes across restarts.
- Added server-loaded `User.institution_id` tenant isolation. `institution_admin`
  is not a system administrator; `admin` is the only cross-tenant role.
- Added owner and tenant helpers that return 404 on a foreign record, plus
  owner/non-owner regression tests for profile, portfolio, report snapshots,
  Cyber DNA snapshots, sessions, and consent.
- Added a startup route audit for protected endpoints without an
  auth/permission dependency, with optional strict fail-fast.
- Split private signals: faculty never receive `career_affinity.view.self`,
  `recommendation.view.self`, or private DNA/GPS/AI permissions. Hidden
  achievements are excluded from course and celebration walls.
- Restricted instructor learner enumeration to learners already in the
  instructor's own courses, in the same tenant.

### Security event store
- Added append-only `security_events` for security, audit, and privacy actions,
  with PostgreSQL RLS: INSERT and tenant-scoped SELECT only; UPDATE and DELETE
  affect zero rows. No delete API. Runtime superuser bypass is warned at startup.
- Added explicit events for sign-in success/failure, MFA failure, password
  change, registration, consent grant/revoke, export allow/deny, RBAC changes,
  break-glass workflow, portfolio share use, and an admin-action mirror.
- Added a sensitive-HTTP fallback, admin query/summary APIs, and redaction of
  secret-like detail keys.
- Documented the store in `docs/SECURITY-EVENTS.md` and retention in
  `docs/RETENTION-POLICIES.md`.

### Break-glass access
- Added time-bound emergency grants for private DNA/GPS/AI, Restricted export,
  and audit access. Off by default; MFA-gated; reasoned; scoped to one learner
  or course; optionally second-operator approved; no extension; post-use review.
- Every use is a `critical` security event. Consent revocation cannot be
  overridden by break-glass.

### Portfolio share links
- Added hashed bearer tokens with a 30-day default lifetime, revocation,
  single-use/max-use limits, live consent gating, and audit events. The raw
  token is returned once and never stored.

### PIA/TRA evidence
- Added `docs/PIA-TRA-FINDINGS.md` with Completed/Partial/Planned status and
  code/test evidence for every PIA and TRA finding.

### Lab metadata contract
- Added `platform/backend/lab_metadata.schema.json` (draft 2020-12) and
  `scripts/validate_lab_metadata.py`. Unknown keys, missing required fields, and
  invalid enum values now fail CI. All 191 labs validate; the loader's legacy
  `name`/`duration_minutes`/`objectives` fallbacks were removed.

### Cyber DNA v3 — Phase 1
- Added the Cyber DNA bounded context (`app/cyber_dna`) with its own
  `dna_evidence_records` and `dna_snapshots` tables (migration `0032`). It does
  not read exercise tables and has no foreign keys into them; the exercise
  platform emits a versioned `ActivityCompleted` event.
- Evidence is append-only and idempotent per event and competency. Competency
  scores, a five-signal behavior profile, and a voluntary interest vector are
  derived from it.
- Career affinity is **gated** until a learner has 30+ labs, 3+ domains, and
  100+ competency observations. It is descriptive, never a probability.
- Added owner-only `/api/dna/v3/...` endpoints behind
  `cyber_dna_v3_enabled=false`, plus behavior/interest/affinity snapshots.
- Added `scripts/backfill-evidence.py`, an exercise-side adapter for existing
  completions, and explicit DNA erasure in the account-deletion path.
- The design is in `docs/CYBER-DNA-V3.md`.

### Consent revocation and authorization
- Added the `app/consent` bounded context: versioned consent state, immutable
  revocation events, a durable PostgreSQL purge/verify queue, proof-only audits,
  and a file-backed suppression ledger (migration `0033_consent_revocation`).
- Revocation blocks the feature immediately, deletes derived intelligence in one
  transaction, verifies at 0h/24h/7d, and preserves completions, transcripts,
  certificates, achievements, and course progress. `enforce_suppressions()`
  blocks replay and re-applies the ledger after a backup restore.
- Added central consent middleware (`app/consent/middleware.py`) that maps
  derived-data API paths to a consent domain and rejects revoked/purging
  requests before the service runs. DNA ingestion also checks consent and the
  suppression ledger.
- Added the learner UI at **Profile → Security & privacy → AI and career data**
  with per-feature cards, removal progress, audit IDs, retained educational
  records, and consent history.
- Added `app/security/` with an atomic permission catalog, seeded role grants,
  and deny-by-default self/course/shared/read-only policy checks. Auditors are
  read-only, privacy officers can execute revocation work, and administrators do
  not receive private AI/DNA/GPS data by default.
- Added `docs/CONSENT-REVOCATION.md`, `docs/RBAC-PBAC.md`, and expanded the
  privacy notice, security policy, architecture, and user/admin manuals.

### Password breach checks
- Added opt-in checking against the Have I Been Pwned Pwned Passwords range API.
  Only the first five characters of a locally computed SHA-1 digest leave the
  server; the full password and full hash are never sent.
- Wired the check into registration, password change, admin user creation,
  admin password reset, and first-run setup. The setting is off by default;
  network failure fails open. Added service and endpoint tests.
- Documented the control in the security policy, privacy notice, architecture,
  admin settings manual, and student password guide.

### Exercise reuse
- Added exercise ZIP export and admin import. Exports include the lab source,
  compose file, containers, manifest, and README; flags are replaced with a
  placeholder by default. Imports run the existing ZIP validator, preserve the
  metadata header, generate a new flag unless supplied, and create a draft.
- Added row-level export to Admin and Instructor exercise lists and an **Import
  Exercise** modal to the Admin Exercises header.

### Admin and workspace fixes
- Restored **Scan for Exercises** for administrators when `OCR_DEV_TOOLS=0`.
- Fixed **Disk Management** by enabling read-only `SYSTEM` accounting on the
  Docker socket proxy; `BUILD` remains off. The live dev check now returns
  image, container, volume, and build-cache usage.
- Added drag-to-resize dividers to the wide-screen RangeBox workspace, with a
  persisted per-browser split and **Reset layout**.

### Test and documentation updates
- Added consent/revocation, middleware, policy, exercise-transfer, and Docker
  disk-usage tests. The backend suite passes 703 tests; `ruff check app tests` is
  clean. Refreshed the signed supply-chain lock after the proxy change.
- Added `profile-consent.png` and `admin-import-exercise.png` to the manual and
  extended the Playwright manual screenshot script to capture the new panels.

## [5.16.0] - 2026-11-15

### Labs
- Added `network-12-6-appliance-segment`: a dual-homed OpenWrt 24.10.5
  appliance on the training network and an internal control segment. The
  protected service stays off the student lab network, the forward chain is
  default-deny, and the learner pivots with an SSH local forward. Includes the
  workbook page and the NET04 framework mapping.

### Reports
- Added the `learner_snapshots` table (migration `0031`). A career-dossier or
  portfolio export stores its payload, schema and formula versions, factor
  weights, and a content hash. Stored reports re-render from the snapshot, so a
  later scoring change cannot rewrite an old report. Snapshots are owner-only
  and deleted with the account.

### Documentation
- Added `docs-publish.yml`: it builds the user manual (or every site for
  inspection), checks the built tree, and publishes a tarball with
  `SHA256SUMS` and a manifest. Workbook and course sites stay unpublished; see
  `docs/MANUAL-PUBLISHING.md`.

## [5.15.0] - 2026-11-15

### Lab access and stop controls
- Beginner labs now launch a Kali RangeBox by default, and the exercise panel
  offers an explicit **Start with desktop** or **Start with VPN** choice. The
  workbooks say RangeBox or VPN instead of assuming a tunnel.
- Stop Exercise and Stop RangeBox use an accessible in-app confirmation dialog
  with a **Stopping...** state. The previous `window.confirm` silently returned
  false in embedded browsers, so no stop request was sent.
- Unknown routes and `/challenges` redirect to the dashboard or login instead of
  rendering a blank page.
- Registration states that an administrator reviews new accounts, and the public
  config exposes whether approval is required.

### Cyber DNA and Career GPS
- Added an interest-based "Discover your Cyber DNA" first-run flow. New
  learners pick what they enjoy (building, investigating, breaking, defending,
  or not sure) and get three starter exercises instead of an empty dashboard.
- Added a Cyber DNA band to the student dashboard: starter-path progress, class
  and strongest branch, growth-velocity signals, 30/60/90-day trend, and the
  next opportunity.
- Added 30/60/90-day windows to the student learning-analytics chart and to the
  instructor Pulse chart, with a privacy note that instructor charts aggregate
  activity and never rank learners.
- Added growth velocity: completions, hint discipline, challenge stretch, and
  consistency compared with the prior 30 days, exposed with confidence labels
  and minimum-evidence gates. Percentages require 3 completions; career roles
  require 8. The data is personal and never ranked.
- Surfaced Cyber DNA and Career GPS in the sidebar and on the sign-in preview.
- Documented the four-layer model and the anti-gaming/privacy rules in
  `docs/CAREER-GPS-SCHEMA.md`.

### User manual
- Regenerated every manual screenshot from the current Release 5 interface:
  student dashboard and profile tabs, lab workspace, course pages, instructor
  panel and course manager, and the admin console.
- Corrected the navigation, dashboard, lab workspace, course, instructor, and
  admin instructions to match the current UI, including the moved course
  manager, the Live activity and System tabs, and the Exercise plan cohorts.
- Redesigned the manual footer: previous/next page links, a framed meta bar,
  a bottom-right back-to-top control, and figure styling that keeps screenshots
  inside the reading column.
- Removed the synthetic Career Atlas/Momentum preview generator; the manual now
  uses live captures.
- Added `scripts/ui-manual-screenshots.mjs` and
  `docs/MANUAL-SCREENSHOTS.md` so the screenshot set can be regenerated with
  demo credentials instead of ad-hoc scripts.
- Lab discovery and target builds now work after the 027 host hardening:
  deploy pulls grant read access to the bind-mounted lab content, so the
  non-root backend can read `lab.yaml` and `docker-compose.yml`.

### OT/ICS track
- Added `docs/OT-SCANNING-SAFETY.md` and applied the procedure across the OT
  workbooks and hints: written authorization, ARP discovery (`-sn -PR`), a
  delay with `--max-parallelism 1`, specific industrial ports, and identification
  scripts only.
- Added an offline **OT Scan** assistant to the Tools panel and to the running
  exercise header. It validates an IPv4/CIDR target, builds a slow nmap command
  for Modbus, S7, EtherNet/IP, or DNP3, and gates copying on the authorization
  checklist. It never sends a scan.
- Added `ot-1-3-modbus-gateway-bypass`: the PLC sits on an internal control
  network behind a gateway whose write allow-list inspects only function code
  0x06. Students confirm the segmentation, watch a single-register write fail,
  bypass the filter with 0x10, and recover the interlock marker. Includes a
  workbook and defensive guidance on filtering every write opcode.
- Added the missing OT 1.2 and 1.3 workbook entries to the OT wiki navigation
  and refreshed the chapter introduction.
- Added `ot-1-2-modbus-setpoint-tampering`: students write an unauthenticated
  setpoint with function code 0x06, confirm the write, and recover a marker
  exposed after the simulated safety interlock trips. Includes a process
  simulation, a workbook, and write-detection guidance.
- The lab uses the same original pymodbus controller as 1.1. An OpenPLC-based
  target was evaluated and deferred: OpenPLC v4 exposes no Modbus registers
  without an editor-generated program ZIP, and OpenPLC v3 is archived upstream.

### Metasploit Operations track
- Added an original eight-exercise Metasploit track covering workspaces,
  auxiliary discovery, validation, exploitation, Meterpreter, database access,
  pivoting, persistence, and cleanup.
- Added a Metasploitable 2 target image with KVM acceleration when available,
  a TCG software-emulation fallback, read-only snapshots, restricted egress,
  per-exercise flags, and a separate provisioning script. `/dev/kvm` is passed
  into the target only when the host actually exposes it.
- Added student workbooks and a dedicated `msfpt` workbook wiki.
- Documented the independent-content position, OffSec attribution, and Hackers
  For Charity donation information in `docs/METASPLOIT-TRACK.md`.

### Security and performance hardening
- Login now distinguishes "waiting for administrator approval" and "account
  inactive" from a wrong password. The password is verified first, so the
  message does not reveal whether an account exists; wrong passwords keep the
  generic error.
- Added a weekly built-image scan: pinned Syft and Grype build both images,
  publish a CycloneDX SBOM and SARIF, and fail on a fixable critical. The
  dependency audits stay advisory; this gate covers the OS packages in the
  images.
- Audit rows now use uvicorn's proxy-sanitised client address instead of the
  first, client-controlled `X-Forwarded-For` value.
- The supply-chain lock is now verified against a pinned release fingerprint in
  CI and the install/update scripts, using a throwaway GnuPG keyring.
- Authentication dependencies run in the threadpool and reuse the request
  database session for the revocation check instead of opening a second
  connection per request.
- The instructor course list uses grouped count queries rather than three
  queries per course.
- Lab spawns now reject privileged containers, host networking, host bind
  mounts, unexpected devices, and dangerous capabilities at runtime.
- Lab services receive a default process limit and drop host-level
  capabilities; SETUID/SETGID remain available for privilege-escalation labs.
  The process limit is written as `pids_limit`, or as
  `deploy.resources.limits.pids` when the compose file already has a `deploy`
  block, so Compose accepts both shapes.
- Container bases are pinned by digest and refreshed with `apt-get upgrade` or
  `apk upgrade` at build time. The backend runtime no longer carries `curl`,
  `gnupg`, `pip`, `setuptools`, or `wheel`.
- The backend runtime and CI moved from Python 3.11 to 3.13, which clears the
  interpreter findings that only had fixes on newer minor branches. The full
  suite passes against PostgreSQL 17 on 3.13.
- Added `deploy/host-hardening.sh` for the two low-risk Lynis items (umask 027
  and disabled core dumps). It is idempotent and previewable with `--dry-run`;
  applying it needs root on each host.
- Added `docs/SECURITY-SCANNING.md` with the Syft, Grype, and Lynis procedure,
  before/after image counts, and the triage of the findings that remain.
- The image builds make copied source and static tool files readable by the
  runtime user and the nginx worker after the 027 host umask, without making
  code writable.

### Live memory forensics
- Added Forensics level 3 with a KVM/TCG Ubuntu 22.04 target, AVML acquisition,
  and a student workbook for memory analysis with Volatility and strings.
- Documented the Ubuntu cloud image and MIT-licensed AVML sources; neither the
  guest image nor the acquisition binary is committed.
- Fixed the workbook wiki builder to fall back to the repository `.env` and to
  infer the running compose project, so a rebuild targets the volume the
  frontend actually serves.

## [5.14.0] - 2026-11-14

### Course cohorts and certification
- Added opt-in **strict cohort access** for a course. When enabled and at least
  one cohort has an exercise-set requirement, course detail, scoreboard, and
  course-scoped achievements use only the learner's cohort labs.
- Added a **default cohort** and **Sync enrollments** action; new enrollments
  are placed in the default cohort when strict mode is on.
- Course-scoped Clean Sweep and custom `course_completed` achievements now use
  the same visible lab set as the course page.
- Reviewed the certification question banks (81 items, 9 pathways, 69
  references) and recorded the 14 November review.
- Fixed certificate PDFs ignoring the selected design; the PDF now uses the
  same classic/executive/modern/minimal design as the page.
- Reloading a certificate route now replaces the previous recipient, level, and
  certificate ID instead of leaving stale data on screen.

### Security
- Rotated the release signing key. `v5.14.0` is signed with
  `68A817762C831475F00DB54E775050A4C4921814`; the previous key remains
  published for verifying older tags.

### Documentation
- Workbook and documentation links now open synchronously from the click, so
  browsers do not block them as popups after the auth-cookie request.
- The Workbooks page refreshes the wiki auth cookie on mount.

## [5.13.1] - 2026-11-14

### Open Badges
- The public credential viewer now verifies the Ed25519 JWT signature against
  the issuer JWKS and reports verified, invalid, or unavailable.
- Public issuer, achievement, subject, and credential endpoints allow
  browser-based third-party viewers through an explicit CORS policy.
- Added a regression test for the Open Badges 3.0 compatibility fields
  (`vc.id`, `criteria.id`, image, issuer profile, credential schema).

## [5.13.0] - 2026-11-14

### RangeBox
- RemnuxBox now uses KasmVNC (Ubuntu 24.04 package), completing the transport
  migration for Kali, Ubuntu, and REMnux. All three images pin `publicIP` to
  loopback so they start on isolated lab networks without STUN/internet.
- The platform's transport probe keeps noVNC available for older images.

### Lab operations
- Backend composes now set `DOCKER_CONFIG=/tmp/.docker`, so on-demand lab
  builds by the non-root backend no longer fail with
  `mkdir /.docker: permission denied`.
- The sidebar compacts its brand and nav rhythm on shorter laptop windows so
  Teaching and Operations links are not pushed below the fold.

### Export labels
- CSV reports and activity exports prepend visible classification/owner/
  handling comments; Markdown and HTML dossiers/portfolios carry a visible
  label block in addition to the `X-Data-*` response headers.

### Open Badges
- Event awards can be issued as hosted Open Badges from the event certificate
  page; eligibility and event-end rules match the PDF certificate.
- Hosted achievements now expose deterministic PNG badge artwork, referenced
  from the credential's achievement and issuer `image` fields.
- Credentials add `criteria.id`, `credentialSchema`, issuer profile type, and
  a raw JWT endpoint (`/api/badges/credentials/{jti}/jwt`) for third-party
  viewers. The credential viewer displays the badge artwork.

## [5.12.0] - 2026-11-14

### RangeBox
- UbuntuBox now uses KasmVNC (Xvnc plus its built-in web server) instead of
  Xvfb + x11vnc + websockify, matching the Kali RangeBox. It is pinned to the
  Ubuntu 22.04 KasmVNC 1.5.2 package with a SHA-256 check.
- The platform's existing transport probe selects the KasmVNC client for
  UbuntuBox automatically; RemnuxBox remains on noVNC until its image is
  rebuilt.
- Both KasmVNC images pin `publicIP` to the loopback address so they start on
  isolated lab networks without STUN/internet.

## [5.11.0] - 2026-11-14

### RangeBox and learning workspace
- The Kali RangeBox now runs KasmVNC (Xvnc plus its built-in web server)
  instead of Xvfb + x11vnc + websockify. KasmVNC provides native dynamic
  resize, clipboard, and its own control bar.
- The platform serves a pinned, unmodified KasmVNC 1.5.2 browser client from
  `/kasm/` and proxies only the WebSocket. The client is never loaded from the
  student's container.
- `/api/rangebox/transport` probes each running container and selects KasmVNC
  or noVNC per image, so mixed and rolling rebuilds keep working. UbuntuBox and
  RemnuxBox remain on noVNC until rebuilt.
- Wide screens now present the desktop, exercise briefing/flag, and workbook in
  one workspace instead of three tabs. The exercise flag card is sticky, has
  Paste/Enter submission, and links directly to hints.
- Beginner exercises open the workbook taller and show a workbook-led callout;
  compact screens keep the tab shell.
- For KasmVNC sessions, the platform hides its noVNC-only quality, clipboard,
  and Ctrl+Alt+Del controls and offers **Reload desktop** with a fresh
  WebSocket ticket. Admin "View As" remains read-only at the proxy.
- KasmVNC is GPL-2.0; package, SHA-256, source, and the custom CSP are recorded
  in `docs/KASMVNC.md` and `THIRD_PARTY_NOTICES.md`.

### Role-aware navigation
- Administrators now land on the Admin interface and no longer see the learner
  Ops Center, Academy, Tools, or RangeBox navigation. The Admin sections are
  split into Administration and Operations.
- Instructors keep the learner menu (including RangeBox and workbooks) plus a
  Teaching section for their courses, exercises, reports, and surveys.
- The sidebar shows the signed-in role beside the account name. Administrators
  keep profile, privacy mode, logout, and the manual; the admin RangeBox
  capacity and stress tools remain under Admin settings.
- Admin live-activity rows show RangeBox status without opening the student
  desktop.

### Export data labels
- New **Settings → Data labels** option controls a classification (Public,
  Internal, Confidential, Restricted), export owner, optional handling note,
  and generation timestamp.
- A response middleware labels every attachment, PDF, and CSV download with
  `X-Data-Classification`, `X-Data-Organisation`, `X-Data-Handling`,
  `X-Data-Source`, and `X-Export-Generated-At`.
- PDF report, transcript, certificate, event-certificate, analytics, and
  exercise-test exports write the label into document properties.
- Personal-data and provider JSON exports include an `export_metadata` object.
  The admin settings panel previews the label before saving.

## [5.10.0] - 2026-11-14

### Open Badges
- The profile now lists issued Open Badges with status, issue date, name-sharing
  state, viewer links, copy-link, and a toggle to include or omit the display
  name on the public credential. Name-sharing changes are audited, and a
  revoked credential cannot be changed.
- Changing the issuer URL after credentials exist now requires explicit
  confirmation; older credentials keep their original issuer and status URL.
  The issuer form stays disabled until the current settings load.

## [5.9.1] - 2026-11-14

### Open Badges
- The admin Open Badges panel can revoke an active credential with a reason; the
  action is audited and the list refreshes to show the new status.

## [5.9.0] - 2026-11-14

### Open Badges
- Added an admin **Open Badges** settings panel: issuer name and URL, current
  key ID, signing-key count, credential count, recent credentials, and key
  rotation.
- Key rotation publishes the old public key in the JWKS so credentials signed
  before rotation still verify.
- Added a public `/badges/:jti` credential viewer: achievement, issuer, status,
  recipient (or pseudonymous subject), JWKS link, JWT copy/download, and raw
  claims. The certificate page now links to the viewer.
- Added admin-only badge settings/list/rotate endpoints; changes are audited.

## [5.8.1] - 2026-11-14

### Fixes
- Badge eligibility now evaluates only the labs in the requested level, not every
  lab in the track. The first build incorrectly required all track labs before
  issuing a level credential.

## [5.8.0] - 2026-11-14

### Open Badges 3.0
- Hosted **JWT-VC** credentials for completed level certificates, signed with
  Ed25519. The issuer key is generated on first use and stored encrypted; the
  public issuer profile and JWKS are published.
- Learners issue a badge from the certificate page, see the credential link, and
  can copy it. Sharing is opt-in; the credential subject is pseudonymous by
  default, with an optional display name.
- Credentials expose a status endpoint and an audited admin revocation path.
  Migration `0029_open_badges`.
- Phase 1 covers level certificates; event awards, badge images, and third-party
  viewer compatibility testing remain follow-ups.

## [5.7.0] - 2026-11-14

### About
- Added real host package/reboot status. `scripts/collect-host-health.sh` records
  the OS, kernel, uptime, upgradable/security package counts, reboot-required
  flag, and disk free space into the backend's backup volume; About reads it and
  adds an **OS packages** maintenance row and a checked-at summary.
- The collector runs at boot and every six hours from the deploy user's crontab;
  it needs no root and no new mounts.
- Added a **Platform maintenance** browser pass across Admin groups, System
  metrics, About, the instructor overview, and Exercise plan in dark and light
  themes; no console errors.

## [5.6.0] - 2026-11-14

### Cohort enforcement
- Labs in an exercise set required for a learner's cohort now count as course
  access and open without the sequential-track prerequisite lock. The course
  detail listing includes those labs. Cohort-specific access is additive; it does
  not remove anything assigned course-wide.

### Instructor reporting
- The instructor Overview can filter to one student inside a selected course.
  Cards and trends then reflect that learner only; cross-course student filtering
  is intentionally not offered.

### About
- The About page has a **Platform maintenance** section: live host OS, kernel,
  Docker, Python, PostgreSQL, schema, and build toolchain versions with supported/
  target status and the upgrade path. It also shows the operator upgrade and
  rollback commands and the readiness/runbook references.

## [5.5.0] - 2026-11-14

### Course planning
- Added cohorts, exercise sets, and requirements to a course, with migration
  `0028_course_planning`.
- Instructor course workspace has an **Exercise plan** tab: create cohorts and
  pick members from the enrolled roster, build exercise sets from the course
  labs, attach a completion rule (all / percent / count) with a due date and
  note, and see coverage by cohort.
- Coverage shows learners, met/missing counts, overdue state, and per-learner
  completion for the instructor. Usernames respect privacy mode.
- Requirements are planning and coverage in this phase; platform-wide exercise
  access is unchanged. Enforcement of cohort-specific access is a later change.

## [5.4.0] - 2026-11-14

### Instructor
- Added a cross-course **Overview** to the instructor panel: cards for courses,
  unique learners, active learners, completion, completed pairs, and pending
  reviews; a completion/active-learner trend chart; and a course table.
- Filters: 7/30/90-day windows, custom start/end dates, and a single-course
  filter. Course rates are suppressed below five learners; no learner is ranked
  or named. Existing course management tabs are unchanged.

## [5.3.1] - 2026-11-14

### Navigation
- Admin tabs are grouped into People, Learning, Operations, and Configuration
  instead of one flat row; tab keys and routes are unchanged.
- Workbooks moved into the Academy sidebar section for every role; the admin
  Resources section keeps the user manual.
- Added the Academy/instructor/reporting information-architecture proposal
  (`docs/ACADEMY-INSTRUCTOR-REPORTING-IA.md`), including cohorts, exercise sets,
  requirements, trend metrics, and privacy thresholds.

## [5.3.0] - 2026-11-14

### System view
- Added a **Metrics** sub-tab to Admin → System with CPU load, memory, disk,
  active lab sessions, DB connections, live RangeBoxes, and container/image
  counts. Each card shows the current value and an inline history graph, with
  1-hour, 6-hour, 24-hour, and 7-day windows.
- Metrics are sampled every minute from host load/memory/disk, PostgreSQL, and
  the container runtime, retained for 30 days. Admin-only
  `/api/admin/system/metrics` and a manual "Sample now" action back the view.

## [5.2.2] - 2026-11-14

### Fixes
- The startup lab-egress pass now installs `iptables` in its helper container;
  `alpine:latest` does not include it, so the pass had been failing on both
  hosts while the manually applied rules stayed in place.
- The egress policy is also re-applied at boot and every five minutes from the
  deploy user's crontab on development and production.

## [5.2.1] - 2026-11-14

### Security
- Lab and RangeBox egress is default-deny: the host LAN and published platform
  ports, lab gateways (including SSH), the internet, and link-local metadata are
  blocked. Same-lab ranges, the shared target network, and QEMU guests keep
  working. Host-local services are dropped in a dedicated `OCR-LAB-INPUT` chain.
- The backend reattaches to live RangeBox proxy networks on startup, so a
  redeploy no longer breaks VNC for sessions that stay running.

## [5.2.0] - 2026-11-14

### Audit and impersonation
- Admins can open any user's interaction history; instructors can open it for a
  student enrolled in their course. The report combines activity events with the
  impersonation sessions involving that user, and every view is itself audited.
- Impersonation is now recorded server-side for its full lifetime, with
  **live**, **ended**, and **expired** status. The admin Activity tab shows live
  sessions and accepts a username lookup for the full history.
- `impersonation_sessions` migration `0026`, with start/exit audit detail that
  names the target and session.

### Operations
- Backup transports can now write the encrypted set to an SSH/rsync target, an
  already-mounted NFS directory, an SMB share via curl, an rclone remote, or a
  custom command. Off-host copies are encrypted by default; plaintext requires
  the explicit `BACKUP_ALLOW_PLAINTEXT=1` override.

## [5.1.2] - 2026-11-14

### Operations
- The deployment monitor now supports an `ALERT_COMMAND` hook and writes
  `last-failure.txt`, so failures are actionable without a webhook.
- The backup script can upload the encrypted set to an SMB/NAS target via curl
  (`BACKUP_SMB_URL`, `BACKUP_SMB_NETRC`). The NAS copy remains disabled until a
  service account is provided.

## [5.1.1] - 2026-11-14

### Operations
- Off-host backups are encrypted to the **OCR Offsite Backup** key before
  transfer (dump, erasure ledger, and platform env); the local plaintext dump is
  retained for the weekly restore drill. Verified by decrypting the off-host
  copy and matching the SHA-256.
- `scripts/monitor-deployment.sh` runs every 10 minutes and checks the API
  version, backend health, 8443 workbook origin, containers, disk, local and
  off-host backup age, and certificate expiry. Optional Slack-compatible webhook
  via `~/.ocr-monitor.env`.

### Fixes
- The dev-only LDAP plaintext escape hatch now honors
  `SSO_ALLOW_INSECURE_HTTP`, matching the provider validator. This restores the
  local Dex/OpenLDAP stack without weakening production defaults.

## [5.1.0] - 2026-11-14

### Identity
- Identity provider settings export/import: versioned bundle, fixed dry-run
  first, existing names skipped unless requested, missing secrets force a
  provider disabled, admin-only and audited. Secret values are never exported.
- Removed the unused `meta.module` router branch; modules remain enforced by the
  backend middleware and feature flags.

### Operations
- Production backups now push off-host to `ocr-offsite:/home/<dev-user>/backups/prod`
  after the nightly dump; the weekly restore drill is unchanged.

### Next
- Open Badges 3.0 hosted credentials are planned for 5.2; the build plan is in
  `docs/OPEN-BADGES-3.0-SCOPE.md` and nothing is claimed as shipped.

## [5.0.1] - 2026-11-14

Security and compliance patch on top of Release 5.

### Security hardening
- LDAP: referral chasing is disabled, and plaintext `ldap://` requires an
  explicit `allow_plaintext` opt-in; `ldaps://` or StartTLS is the default.
- OIDC: ID-token signing algorithms are restricted to an asymmetric allowlist;
  a provider advertising only `HS*`/`none` fails closed. Nonce comparison is
  constant-time.
- SSO: post-login `return_to` rejects backslash and control-character forms in
  both the backend and the SPA.
- Production: `wiki_frame_ancestor` is set for the real app origins so workbooks
  frame on `https://<prod-host-ip>`, `https://<platform-host>`, and the public IP.

### Review record
- Added `docs/SECURITY-REVIEW-5.0.1.md` covering the SSO review, route-guard and
  bundle exposure check, frontend licence scan, and IdP export assessment.

## [5] - 2026-11-14

Release 5. LTI 1.3 Advantage, per-student accommodations, human review, the
tabbed workspace, and the associated procurement evidence. Production and
development both run this release from `main`.

### LTI 1.3 Advantage
- Platform registry, OIDC third-party login (GET and form POST), signed
  `id_token` validation, single-use state, external-identity linking, and the
  SPA ticket exchange.
- AGS 2.0: private_key_jwt token exchange, line items, reviewed score passback,
  result retrieval, and an append-only ledger.
- NRPS 2.0: explicit roster sync with the minimum subject/role/status/context
  fields and LIS 2.0 membership parsing.
- Deep Linking 2.0: single-use picker, signed response, lab launch content
  items, selection limits, and an embeddable picker/callback.
- Public tool JWKS with an RFC 7638 `kid` on every signed message.
- Verified end to end against Moodle 5.0.2, including a grade reaching the
  Moodle gradebook and NRPS returning the course roster.

### Accommodations
- Per-student 1.0x–3.0x timed-session multiplier and 0–365 day due-date
  extension, managed by instructors and audited.
- Learner pause/resume clock with a reason, a frozen expiry, scheduler
  exclusion, and paused-time credit on resume.
- Append-only `accommodation_events` and activity-log records.

### Learning workspace
- The exercise view uses full-size **Desktop**, **Exercise**, and **Workbook**
  tabs instead of a split grid. The desktop stays mounted across tab switches
  so the VNC session is not dropped. The briefing, flag, hints, and workbook
  remain one click away.
- The same tabs appear for every lab. The Desktop tab shows RangeBox, VPN
  connection guidance, a start prompt, or the mobile notice instead of
  changing the whole page layout. The selected lab and tab persist in the URL
  across refresh and back/forward.
- The RangeBox toolbar is the single desktop bar: the duplicate pane header is
  gone, and connection/clipboard/fullscreen/quality controls stay in one place.
  Left/right arrow keys move between tabs.
- Workbooks can be served from a dedicated wiki origin. Dev uses
  `https://<dev-host-ip>:8443`, so the framed workbook keeps its own storage and
  search without access to the SPA token; the SPA CSP allows that frame.
- The workbook iframe loads only when the Workbook tab is first opened. It
  stays mounted afterwards, so switching tabs does not reload it or lose its
  scroll position.

### Human review
- The exercise result panel states that flag matching is deterministic and
  offers a human-review request. Learners see pending/approved/rejected status
  and the instructor's note.
- Instructors review pending requests per course, approve or reject with a note,
  and every request/decision is audited.

### Minor accounts
- Minor enrollments can record the institution's parental/guardian consent
  reference and the staff member who recorded it. The roster flags missing
  consent, and changes are audited. Identity documents are not stored.
- Each course has a retention date and note. Administrators can preview the
  learner records in scope and record an append-only completion reference after
  the documented backup-and-purge runbook step.

### RangeBox
- Pinned the Kali base image digest and the SecLists commit.
- Baked the wordlists the labs reference at their documented paths: `common.txt`
  (also at `/usr/share/wordlists/dirb/common.txt`), the DirBuster medium list
  (also at `/usr/share/wordlists/dirbuster/`), the DNS top-5000 list, and two
  password shortlists. The upstream medium-list filename moved; the download now
  uses the pinned path that resolves.
- Documented the root-inside-caged-container model and the Firefox content
  sandbox rationale in `RangeBox/SECURITY-MODEL.md`.

### Operations
- Migrations `0015`–`0025`.
- Development `<dev-host-ip>` tracks `main`; live lab spawn, pause/resume,
  accommodation read-back, 10-lab sampling, and an authenticated page pass all
  verified.
- Production `<prod-host-ip>` deployed on 2026-11-14: version 5, Alembic
  `0025_review_requests`, 179 labs, backend/frontend healthy, 8443 workbook
  origin responding.

## [4.0.2] - 2026-11-14

Release 4 production hotfix. Frontend only; schema and API remain Release 4.

### RangeBox workspace
- Desktop, Exercise, and Workbook are full-size tabs instead of a split grid.
- RangeBox stays mounted across tab switches.
- The desktop toolbar wraps in narrow panels instead of clipping controls.
- See [`RELEASE-4-HOTFIX-4.0.2.md`](docs/RELEASE-4-HOTFIX-4.0.2.md).

## [4] - 2026-11-12

Release 4. Enterprise single sign-on, the optional Dex/OpenLDAP test stack, and
the privacy, accessibility, and API-exposure corrections.

### Enterprise SSO
- OIDC authorization-code login with PKCE, state, nonce, discovery, JWKS, and
  issuer/audience/signature validation.
- SAML 2.0 SP-initiated login with signed assertion validation and shared
  RelayState/AuthnRequest state.
- LDAP/Active Directory sign-in with a service bind, user rebind, filter
  escaping, StartTLS, and certificate verification.
- One provisioning/linking service for all adapters: verified-email linking,
  administrator-link refusal, SSO-only accounts, and instructor group mapping.
- Directory role mapping is refreshed on every SSO login, so a group change takes
  effect without an administrator editing the account.
- Optional `sso` compose profile with Dex (OIDC) and OpenLDAP, a generated Dex
  config, LDAP bootstrap users, and an `/idp/` nginx proxy for local testing.
- The local administrator password login remains as break-glass access.

### Security
- The backend now trusts `X-Forwarded-For`/`X-Forwarded-Proto` only from
  loopback and private Docker bridges. Per-IP rate limits and audit rows use the
  real client address instead of the nginx container address.
- SSO states and tickets remain single-use, provider-bound, and short-lived.
- The API-docs and module gates read their setting fresh on every request, so an
  administrator disabling either takes effect immediately instead of after the
  settings cache expires.
- nginx returns 404 for `/docs`, `/redoc`, and `/openapi.json` on the public
  origin; API documentation is never served through the learner-facing host.
- SSO callback failures now render curated user messages instead of raw backend
  error details.
- The CI CSP-hash check fails on both missing and stale inline-script hashes;
  the `v-html` exception remains limited to the two reviewed DOMPurify sites.
- Workbook and launch links go through `safeHttpUrl` and open with
  `noopener,noreferrer`.
- Documented the HttpOnly session-cookie migration roadmap, including CSRF,
  refresh/revocation, wiki-gate, and acceptance criteria.

### Privacy
- Subject-access export now includes external identity links and SSO session
  metadata, without the encrypted ID token or provider secrets.
- Account erasure explicitly removes external identities, SSO sessions, and SSO
  tickets and records the counts in the erasure result.
- Added identity-federation data to the privacy and procurement documentation.

### Accessibility
- The institution sign-in panel is a labelled section with a heading, visible
  directory-field labels, per-provider accessible button names, error
  associations, `aria-busy` state, and visible focus styles.
- Cyber DNA and Career GPS use one scale (`/99` for DNA), an accessible
  "How this is calculated" disclosure, and a zero-evidence start card instead of
  an empty radar chart. Career GPS labels each family's evidence band.

### Network device topology
- Added `x-ocr-topology` to Compose: nodes, roles, and point-to-point links are
  validated as data, then expanded into per-session `/29` networks with static
  addresses, forwarding, routes, and node environment.
- Added the reviewed `ocr-lab/topology-node` image with `router`, `host`, and
  `service` roles, SSH, a status endpoint, and a flag service.
- Rejected privileged containers, arbitrary images, host networking, bind
  mounts, hostile capabilities, and reserved environment keys.
- Added the routed-path demo lab plus two-router transit, firewall service path,
  and multi-service router labs, with workbook chapters, engine unit tests, and
  image-only topology support in the static validator.
- Added a guided and an independent Forensics variant on the same engine, with a
  decoy service in the independent version, so learners can choose their pace.
- Added YARA fundamentals and a YARA + incident-log triage scenario, and a
  Windows AD fundamentals lab plus an AD-to-SMB credential-reuse scenario.

### Learner experience
- Dashboard and profile now use the same visible-exercise denominator, and the
  dashboard course matrix, course card, course detail, and profile all use the
  same enrolment-aware completion rule. The course-card percentage rounds
  half-up so it matches the course page.
- New learners see an evidence-first profile: five tabs, no Career GPS or
  Portfolio tab, no zero-evidence career affinity, and a progress-only Learning
  record with **Show all tracks** for the rest.
- Experienced learners can focus the profile on a course, track, certification,
  or career goal, with course/track/certificate progress lenses and a searchable
  focus list. The career target is promoted to the top of the Portfolio tab.
- The title collection is collapsed by default with an **Unlocked only** filter,
  and achievement badges use the shared SVG icon system instead of emoji.
- Workbook actions and profile status badges use the shared colour tokens.
  Track difficulty chips, VM status dots, and the safe admin/track status
  surfaces use the same tokens; custom-achievement authoring now uses the SVG
  icon picker.

### Documentation
- Added the compliance posture, procurement traceability, accessibility
  statement, automated-scoring statement, HECVAT answer pack, LTI design
  contract, DPA template, and Release 5 scope.
- Release 4 does not claim LTI, multi-tenancy, a per-student accommodation
  engine, a TA role, a signed VPAT, SOC 2, or ISO 27001.

### Fixed
- Event certificates now transliterate characters the built-in PDF fonts
  cannot encode, so an event date with an en dash (or an accented name) no
  longer fails certificate generation.

## [3.1.1] - 2026-11-05

Enterprise SSO adapter release.

### SAML 2.0 sign-in
- SP-initiated SAML login with signed assertion validation, audience/recipient
  checks, and AuthnRequest ID validation through `python3-saml`.
- Shared PostgreSQL state stores the RelayState and AuthnRequest ID, so the ACS
  can run on a different API replica from the login start.
- ACS endpoint at `/api/auth/sso/saml/{id}/acs`; the SP entity ID and ACS URL
  are shown in the provider card.
- Optional signed AuthnRequests with an SP certificate and private key.
- Attribute mapping for email, username, name, and groups, with an optional
  instructor group.

### LDAP and Active Directory sign-in
- Service bind, user search, and a user rebind to verify the password.
- LDAP filter escaping, StartTLS, certificate verification, and a configurable
  server timeout.
- Attribute mapping for email, username, name, and groups, with an optional
  instructor group.
- Direct institution-account form on the login page; failures distinguish bad
  credentials from a directory outage.

### Shared identity policy
- OIDC, SAML, and LDAP now use one provisioning and linking service.
- Verified-email linking, administrator-link refusal, and SSO-only accounts are
  identical across adapters.
- New accounts can be provisioned as student or instructor through group
  mapping. External identities never receive administrator access.
- Provider test actions validate OIDC discovery, LDAP service bind, and SAML
  settings.

### Documentation
- Added `docs/SSO-SAML-LDAP.md`; updated the OIDC guide, ADR 0004, the
  Enterprise manual supplement, editions, and supported versions.

### Limits
- SAML RP-initiated logout/SLO remains local; OIDC logout remains the only
  IdP-initiated logout path.
- A formal SSO security review remains.

## [3.1.0] - 2026-11-05

Enterprise single sign-on release.

### OIDC SSO
- Authorization-code login with PKCE, state, nonce, discovery, JWKS, and
  issuer/audience/signature validation.
- Shared PostgreSQL flow state and one-time SPA exchange tickets. Any API
  replica can complete a callback started on another replica; no sticky
  sessions are required.
- Stable public callback URL derived from `PUBLIC_BASE_URL`.
- Auto-provisioning, auto-approval, verified-email linking, and SSO-only
  accounts. Administrator accounts are never auto-linked.
- A local break-glass administrator remains available.
- Provider test endpoint for OIDC discovery and JWKS reachability.
- The provider card shows the exact redirect URI to register at the IdP.
- Activity and audit events for SSO login, provisioning, and linking.
- RP-initiated logout when the provider advertises an end-session endpoint.
  The ID token is stored encrypted and removed after use.
- New `password_login_disabled` account flag and `external_identities`,
  `sso_login_states`, `sso_login_tickets`, and `sso_sessions` tables.

### Documentation
- Added ADR 0004 (SSO HA contract) and `docs/SSO-OIDC.md`.
- Updated the Enterprise manual supplement and login guide.
- Moved the Enterprise version line to **3.1.x**.

### Limits
- SAML and LDAP login adapters are not part of 3.1.0; their settings remain.
- A formal SSO security review remains.

## [3.0.3] - 2026-11-05

### Learner profile
- Added **Skill DNA**: five activity-based traits (Explorer, Builder, Defender,
  Investigator, Leader), a class, a tier, and a certification alignment card on
  the profile.
- Added achievement **titles**. Unlocked titles can be equipped or cleared; the
  class title returns when no achievement title is equipped. Hidden titles stay
  secret until unlocked.
- Added the **Title collection** and the equipped-title badge on the profile.
- Added explicit course, competition, advanced-lab, and teaching signals to the
  Leader trait.
- Added the metric model in `docs/SKILL-DNA.md`.

## [3.0.2] - 2026-11-05

Maintenance release for the Enterprise line.

### Admin user management
- The Users table shows the last sign-in time, with a relative label and the
  exact timestamp on hover.
- Added filters for status, role, last sign-in window, and VPN registration,
  plus a sort control, result range, clear-filters action, and empty state.
- Role and account status are separate columns; the table has accessible
  headers and a stacked layout on narrow screens.

### Reliability
- Rate limiting now degrades to in-process limits when Redis is unavailable
  instead of returning HTTP 500 on login.

### Design and release
- Added the OpenCyberRange Design Tester skill for light/dark, layout, filter,
  and accessibility reviews.

## [3.0.0] - 2026-11-04

Enterprise release line.

- LDAP, OIDC, and SAML identity-provider settings with encrypted secrets and
  audit logging (settings-only; login federation remains in the Enterprise HA
  workstream).
- Enterprise inherits the Professional 2.1 analytics, reporting, competency,
  feedback, certification guidance, and admin security changes.
- Multi-host HA, gateway failover, multi-tenancy, LMS integration, and
  regulatory reporting remain in the Enterprise programme; see
  `docs/V3-HA-LAB-POOL.md` and `docs/EDITIONS.md`.

## Edition model

- **Community / Academic 1.1** — supported single-host teaching platform, lab
  and workbook improvements, exercise authoring, maintenance, and security.
- **Professional 2.0** — Community / Academic plus analytics, reporting, cohort
  analysis, competency evidence, accreditation support, and research exports.
- **Enterprise 3.0** — Professional plus HA, SSO, enterprise reporting,
  multi-tenant support, LMS integration, and compliance reporting. See
  `docs/EDITIONS.md`, `docs/decisions/0002-edition-model.md`, and
  `docs/decisions/0003-edition-scope-refinement.md`.

### Professional and Enterprise priorities

- Competency Framework Engine.
- Student Feedback Engine.
- Radar / Spider Web Reporting.
- Exercise Health Analytics.
- Instructor Intervention Dashboard.

These five priorities are Professional 2.0 and Enterprise 3.0 only. See
`docs/PROFESSIONAL-PRIORITIES.md` and `docs/PROGRAMME-REPORTS.md`.

## [Release 3] - 2026-11-12

### Cyber DNA 2026.14
- Branch and overall scores are capped at **99**, never 100.
- Each branch decays from its own last practice date (99% at 15-30 days, 97%
  at 31-60, 94% at 61-90, 90% after 90) and a new completion in that branch
  restores it.
- The profile reports a **40-hour continuing-education** target over the
  trailing 12 months and a **30-day directional trend** rebuilt from completion
  and quiz timestamps.
- Spider-chart points scale with **evidence strength**: clean, unaided,
  advanced, assessment, and high-scoring quiz work weighs more.
- The public `signals` payload is JSON-safe, so a populated profile no longer
  returns 500 on serialization.

### Career GPS signal
- The GPS shows an active or fading practice signal from completions in the last
  30 days. Active domains shimmer; quiet domains fade and appear as **fading
  interest signals** with a prompt to revisit.

### RangeBox and workbook
- The workbook pane hides MkDocs chrome, uses the full width, scrolls
  independently, and grows to 58vh with **Expand**.
- The RangeBox can **pop out** into its own resizable window while the main tab
  keeps the briefing, notes, and workbook.
- noVNC gains a stream-quality selector, Ctrl+Alt+Del, native fullscreen, focus
  on connect, and clearer security/credential failure messages.
- The flag field captures `OCR{...}` from the desktop clipboard, cleans pasted
  text, and offers **Paste**, **Read clipboard**, and **Use as flag**.
- The RangeBox is **text-only**: file drops, file pastes, and drag-out are
  rejected. No files leave or enter the desktop.
- The user manual adds **Navigating your Cyber DNA** with dev screenshots; the
  admin guide adds **Cyber DNA and RangeBox Operations**.

### Community events
- The **Events** tab keeps platform events at the top and adds an **Around the
  area** calendar underneath.
- The calendar combines internal platform events with community events and
  lists upcoming entries, with source links for SWOCTS Hub and Cyber Hive YXU.
- Community events are explicitly outside Cyber DNA, course credit, and platform
  scoring. The user manual adds **Community Events**.

### Tools
- CyberChef 11.5.0 is now a pinned, SHA256-verified static build served from
  the frontend image at `/tools/cyberchef/`. The Tools panel loads it
  same-origin, so it works on isolated ranges and no longer depends on
  `gchq.github.io` or a widened `frame-src` policy. The location carries a
  tailored CSP with the release's inline-script hashes pinned.

### Reliability
- The expired-session cleanup pass now runs in a worker thread. It performs
  synchronous SQLAlchemy and Docker teardown, so running it on the event loop
  could freeze every request in the single-worker deployment (symptom: every
  page stuck on "Loading…", `/health` timing out).
- Startup schema and ledger advisory locks now time out after 30 seconds
  instead of waiting indefinitely, and Alembic no longer disables existing
  loggers, which had hidden all startup output after the migration step.

## [2.7.0] - 2026-11-11

### Learning
- Added `has_quiz` to each track level and show the level **Quiz** button only
  when the level is complete and an active quiz bank exists.
- Seeded the Beginner level quiz banks: 5 questions for Stage 1, 5 for Stage 2,
  4 for Stage 3, and 4 for Stage 4, with a passing score of 70. The seed script
  is `platform/backend/app/scripts/seed_level_quizzes.py`.
- Added `scripts/ui-learning-smoke.mjs`, which compares the rendered Quiz and
  Certificate buttons with the track API for every level.

### Labs and network
- VPN-only sessions now reveal target IP addresses and the hosts-file mapping;
  RangeBox sessions keep addresses hidden unless `show_target_ips` is set.
- Installed and persisted the WireGuard client-pool route
  `10.255.0.0/16 dev wg0` in `scripts/setup-range-server.sh`, with
  `scripts/fix-wireguard-client-route.sh` for existing hosts.
- Lab cleanup now preserves networks owned by a session that is still
  `starting` or `running`, so a stop/relaunch no longer removes the live
  environment.

### Operations
- Added `docs/DEPLOYMENT-RUNBOOK.md` with pull, rebuild, prebuild, quiz-seed,
  and health commands for development and production.
- The status dashboard reads its host map from `docs/status-hosts.json`.
- Added the public verification smoke and event-certificate PDF layout test.

## [2.6.0] - 2026-11-10

### Events and certificates
- Added event certificates for participation, placement (1st, 2nd, 3rd), and
  trophy challenges (First Blood, Clean Sweep, Perfect Event).
- Certificates render the event logo and gold/silver/bronze sponsor marks in the
  app and in the PDF, and use deterministic `OCR-EVT-` IDs with a SHA-256
  digest.
- Added `/api/competitions/{id}/certificates` and
  `/api/competitions/{id}/certificate/{award}?format=json|pdf`; certificates are
  issued only after the event ends to approved, opted-in participants, and
  placement/trophy awards require the matching event achievement.
- Public verification now accepts event IDs and returns event/award metadata
  without scores or account identifiers. The verification form validates both
  track and event ID formats before enabling submission.
- Added certificate links to the competition detail page and an event mode to
  the certificate view. Certificate opt-out also hides the event verification
  URL and QR code.
- Documented the award model, ID format, API, privacy rules, and tests in
  `docs/EVENT-CERTIFICATES.md`.

### Reporting
- Added a decision-led instructor report library: course health brief, exercise
  diagnostics, coaching queue, and the full student record pack.
- Reports carry a report ID, SHA-256 checksum, and HMAC-SHA256 manifest
  signature; PDFs print the ID and CSV files include it.
- Added cohort mean/median solve-time and hint-use baselines, plus an
  engagement signal for unusually fast, hint-free completion. The signal is a
  support prompt, not an AI accusation or ranking.

### Privacy
- Added under-18 reporting privacy. When enabled, the learner is excluded from
  instructor reports, course analytics, coaching queues, public leaderboards,
  and competition scoreboards; their own dashboard still works.
- Added public certificate verification opt-out. When disabled, the public
  verifier returns the generic invalid result and the certificate payload omits
  the verification URL and QR code.
- Added public `/about` for first-time visitors; detailed installation inventory
  moved to `/about/installation`.
- Added `Cache-Control: no-store` to `/api/about` so a stale release version is
  not cached after deployment.

### Labs and tools
- Added CyberChef to the student Tools menu and the active-lab panel.
- Added three entry-level Beginning Cybersecurity Grade 9 CyberChef labs: Base64 decode,
  Caesar shift/ROT13, and a two-layer Base64 + ROT13 message, with workbook
  pages.
- Added three Grade 9 digital-safety labs: read a lookalike link without
  clicking it, identify a disguised file before opening it, and a capstone that
  combines both, with workbook pages.
- Added a Grade 10 email-metadata lab covering envelope and display headers,
  `Received` chains, SPF/DKIM/DMARC results, and custom `X-` headers.
- Added three Grade 10-12 Digital Frontier labs: lost-phone MFA recovery, media
  provenance verification, and a crypto rug-pull investigation, with workbook
  pages, quizzes, badges, titles, certification pathways, and NICE mappings.
- Added the Identity & Access track with three labs: secure authentication and
  session forgery, OAuth/OIDC redirect and token trust, and joiner/mover/leaver
  lifecycle and access review.
- Hardened the shared Beginning Cybersecurity target with a restrictive CSP, `nosniff`,
  `no-referrer`, frame denial, and a permissions policy.
- Added student-tester and inclusive-curriculum reviews at
  `docs/reviews/CYBERCHEF-LABS-REVIEW.md` and
  `docs/reviews/DIGITAL-SAFETY-LABS-REVIEW.md`.

### Integrity and access
- Added an audited review workflow for unattributed integrity-ledger writes.
  Reviews require an administrator, a decision, a note, and confirmation; the
  review is written to the audit log and append-only ledger.
- Serialized startup schema initialization across workers and made the new
  privacy columns idempotent.
- Refreshed the login/registration pages for AODA: skip links, focus
  management, Caps Lock warnings, password-strength text, target sizes, contrast,
  reduced motion, and explicit privacy/under-18 acknowledgment.
- Redesigned the public certificate verification page with clearer trust,
  privacy, and ID-location guidance.

### Operations
- Deployment, curriculum-seed, discovery, and installer scripts now emit ASCII
  status markers so logs render correctly in Windows terminals and CI.
- Shrunk the WireGuard client footprint: the interface address is `/32`, the
  client routes only its own lab `/24`, and the client pool moved to
  `10.255.x.y`. Existing VPN configs must be re-downloaded; a reallocation
  script and route verifier are included.
- Updated Cyber DNA to formula `2026.13`: raw event joins no longer add Leader.
  Event exercises still count as normal labs, and event success badges (first
  blood, clean sweep, perfect event, placement) still count through
  achievements. Event participation certificates are credentials, not Cyber DNA
  signals.
- Recorded the `v2.6.0` release tag as annotated but unsigned; it points at
  `2835303b`, the commit deployed to production and development on
  11 November 2026. The supply-chain lock remains signed by the release key.

### Security
- Strengthened the shared password policy for registration, password changes,
  and admin resets. It now rejects common bases with a number or symbol appended
  (`Password1!`, `P@ssw0rd2026!`), account-specific words (username, email local
  part, first/last name), repeated patterns, and simple sequences. The
  registration and change-password fields mirror the same checks before submit.
- Added password-policy regression tests covering common-password shortcuts,
  context words, repeats, sequences, and strong passphrases.
- RangeBox launch failures now report the actual cause. A missing desktop image
  returns a specific `409` response instead of a generic server error, and the
  launcher disables images that are not installed on the host.
- The orientation tour now stores its "seen" state on the user account as well
  as in browser storage. It no longer reappears after a change of hostname or
  port, cleared site data, or a second tab racing the first.

### Exercise workspace
- Desktop RangeBox exercises now open in a combined workspace: RangeBox
  top-left, scenario/details and the flag panel on the right, and the workbook
  as a framed pane along the bottom. Phones keep the existing stacked panel.
- The workbook pane has an Expand/Restore control and an open-in-new-tab
  fallback; the flag panel stays visible while the details scroll.
- Launching from the exercise panel now honours the lab's desktop image, and a
  lab whose tools list says `rangebox` launches a Kali desktop instead of
  starting VPN-only.
- Fixed lab-attached RangeBox VNC: the proxy network used the Docker gateway
  address (`.1` on a `/30`) for the desktop, so the viewer stayed on
  "Connecting". It now uses a `/29` with the desktop at `.2` and the backend at
  `.3`, and replaces legacy `/30` networks.
- Student-tested on the Beginning Cybersecurity RangeBox First Steps lab: desktop connected,
  workbook loaded, flag completed the exercise, and the mobile view remained
  single-column without horizontal overflow.
- **Open in new tab** now opens the resolved `/rangebox?...` URL in a new tab.
  It previously routed the exercise tab in place, despite the button label.
- The workbook CSP now allows the Material for MkDocs Google Fonts stylesheet
  and font files. The SPA policy stays strict.
- Added `scripts/ui-workspace-regression.mjs`, which walks the workspace as a
  dedicated test student and test instructor, exercises Expand/Restore, both
  new-tab controls, hint request, invalid-flag handling, and Stop, and records
  JSON evidence plus screenshots. Final run: **44/44 checks passed**.
- Fixed a stop/relaunch race: background cleanup for an old session could remove
  the network and RangeBox created by a newer session for the same lab, which
  silently launched the new lab VPN-only. Cleanup now defers to a newer
  starting/running session and only marks the old row stopped.

### Curriculum and documentation
- Reorganized **WEB01 Web Reconnaissance** into a 12-page beginner-readiness
  chapter: scope preflight, HTTP orientation, browser observation, technology
  fingerprinting, bounded discovery, virtual hosts, public metadata, inputs and
  sessions, TLS and headers, findings, comprehensive reconnaissance, and review.
  The six existing labs keep their targets, flags, and behaviour; their
  `workbook:` paths now point at the new pages.
- Added **Educational material provenance** (`docs/EDUCATIONAL-PROVENANCE.md`)
  covering ownership, source-of-truth files, review status, framework references,
  synthetic content, AI assistance disclosure, licensing, and change control.
- Updated the README, Lite quickstart, platform overview, interface guide,
  exercise and RangeBox review, UI verification, privacy notice, and data
  deletion runbook for the combined workspace and the beginner track.
- Added desktop, light-theme, and mobile workspace screenshots to the docs.

### Licensing
- Added CyberChef attribution (Apache-2.0, external tool) to the third-party
  notices, About lab toolchains, and licence bundle.

## [2.5.5] - 2026-11-10

### Security
- Resolved the full open code-scanning set (595 alerts: 69 CodeQL, 526 Trivy).
- Fixed platform path handling in About, stress-test state, exercise testing,
  workbook chapters, and lab uploads; stack traces and daemon details are no
  longer returned to clients.
- Seed scripts now require their development passwords from the environment and
  never print or write them. Audit details redact password, secret, token, and
  key fields.
- Replaced the Admin VNC page's `innerHTML` interpolation with DOM/text nodes.
- Excluded intentionally vulnerable lab target applications from CodeQL; lab
  structure remains gated by `validate-lab.py` and `lab-release-proof.py`.
- Added path-scoped, documented Trivy suppressions for privileged lab images and
  the platform components that need root, privileged ports, or raw sockets.
- Removed `EXPOSE 22` and `RUN cd` from lab builds and replaced fake Stripe,
  Plaid, SendGrid, internal-API, and JWT values with explicit `FAKE_*` markers.

### Data integrity
- Added **Admin → System → Integrity** with a live ledger summary: entries,
  last write, unattributed writes in the last seven days, and covered tables.
- Added `scripts/db-integrity-check.sh` and `deploy/systemd/` units for daily
  quality, ledger, and checksum evidence and weekly signed manifests.
- Added an `occurred_at` index for the ledger status query.

### Upgrade
- Existing 2.5.4 databases upgrade in place. No destructive migration.
- No dependency or image pins changed in this release.

## [2.5.4] - 2026-11-10

### Lab metadata and curriculum
- Standardized all 149 lab manifests on the canonical `title`, `category`,
  `difficulty`, `estimated_time`, `prerequisites`, `learning_outcomes`,
  `mapped_skills`, `assessment_criteria`, and `mitre_attack` header.
- Replaced legacy `name`, `duration_minutes`, `objectives`, and
  `learning_objectives` keys with canonical keys while keeping legacy loading
  fallbacks for existing uploads and records.
- Generated `prerequisites` from the sequential unlock graph and added
  `mapped_skills` using the eight competency axes.
- Added a repeatable standardizer and static schema test for the full catalog.

### Learning outcomes
- Every lab now opens its outcomes with
  `# By completion students will be able to:` and lists 3-5 measurable
  outcomes.
- Rewrote vague openers such as `understand` and `learn` to observable actions;
  removed flag capture from learning outcomes and placed it under assessment.
- The learner exercise brief uses the same heading.

### MITRE ATT&CK
- Added at least one `tactic`, `technique`, `technique_name`, and `detection`
  mapping to every lab.
- Added an ATT&CK panel to the learner brief and exposed the mapping through
  the curriculum API.
- Added validation, a mapping service, and Alembic migration
  `0008_mitre_attack`.

### Instructor and student dashboards
- Added an instructor **Teaching focus** panel for learners one lab from a
  certificate, learners inactive 7+ days, and recent wins.
- Added a seven-day instructor learning snapshot: active students, labs
  completed, average score, and struggling students.
- Added per-course completion progress to student course cards and a workspace
  completion summary.
- Added a course readiness panel with a single next action for invite,
  exercises, assignments, or roster.
- Made student course cards real links with keyboard focus and accessible
  labels.

### Basic learning analytics
- Documented the five minimum metrics: lab started, lab completed, completion
  time, pass/fail, and retry count.
- Defined the instructor score as a transparent 0-100 participation score,
  adjusted for retries and hints.
- Reused existing session, completion, flag-attempt, and activity data rather
  than adding new learner tracking.

### Security and privacy
- Sanitized scenario markdown and validated external URLs to prevent stored
  XSS and unsafe link targets.
- Hardened report and certificate export privacy tests, CSV formula handling,
  and scoped instructor report exports.
- Closed leaked DB sessions, background tasks, and sockets during shutdown.
- Retried achievement writes after deadlocks and preserved the scheduler
  advisory lock without leaving an idle transaction.

### Reliability and performance
- Sized DB pools for worker count, added hot-path indexes, and dropped redundant
  primary-key indexes.
- Fixed the scheduler leader lock so background jobs do not run twice.
- Excluded runtime backend backups from deployment sync.
- Stripped byte-order marks from JSON and YAML release inputs.
- Added deployment performance guidance for the edge proxy.
- On the CTFd-hosted OCR stack at `.41`: increased the backend pool from 4+4 to
  6+6, tuned PostgreSQL planner settings, ran `VACUUM (ANALYZE)`, and reclaimed
  Docker build-cache and dangling-image space.

### Versions and migrations
- Platform, backend image, `/api/version`, and frontend package version:
  **2.5.4**.
- Alembic: `0007_lab_metadata`, `0008_mitre_attack`.
- Runtime pins remain Python 3.11, Node 22 build, PostgreSQL 15, Redis 7.2.

## [2.5.3] - 2026-11-08

### Competency radar
- Added a versioned eight-axis competency model and per-completion mapping
  snapshots.
- Added individual Baseline / Current / Target radar overlays and cohort
  median / interquartile / target overlays.
- Added per-axis evidence drill-down, separate self-confidence, provisional
  labels, mapping versions, and small-cohort suppression.
- Added the 50% assessment / 25% independent / 15% retained / 10% instructor
  scoring model with explicit weight coverage.

### Analytics privacy
- Added `analytics_min_cohort_size` and explicit available, suppressed, and
  no-evidence states to course and exercise analytics.
- Suppressed small cohorts in course feedback summaries and survey responses
  without exposing learner identities.

### Labs
- Recorded difficulty evidence for all 149 labs using platform analytics when
  `n>=5` and a labelled provisional static review otherwise.
- Added workbook and hint exemptions for instructor-led assessments.
- Added ADR 0005 accepting the lab bridge egress risk for 2.5.3.

### Accessibility
- Added PDF title, author, subject, keyword, and language metadata.
- Added the `session_accommodation_percent` timed-exercise accommodation.
- Fixed contrast defects in the skill matrix and analytics RAG badges and made
  activity and analytics table regions keyboard-focusable.
- Verified the competency radar with axe WCAG 2.2 AA at desktop and 320px.

### Supply chain
- Added OCI image version and revision labels.
- Refreshed and signed the supply-chain lock and signed the release tag.

### Privacy
- Added a public PIPEDA-aligned privacy notice at `/privacy`, linked from the
  footer and registration form. The notice uses `privacy@swocts.com` as the
  privacy contact and supplements the SWOCTS Privacy Policy.
- Added `docs/PRIVACY-NOTICE.md` and linked it from the privacy, erasure, and
  backup documentation and README.

### Reviews
- Added the v2.5.3 maintenance plan with the production analytics
  reconciliation, findings register, and release-health targets.
- Added `platform/backend/app/scripts/validate_analytics.py` for repeatable
  dashboard-to-source reconciliation.

## [2.5.2] - 2026-11-08

### Privacy settings
- Added a `privacy_default_on` platform setting under **Admin > Settings >
  Security**. Administrators can now set whether new admin browsers start with
  privacy mode enabled instead of relying on the hard-coded default.
- Added the current-browser privacy toggle to the same settings screen. The
  sidebar toggle remains available.
- Explicit per-browser choices still win. Legacy auto-written `"on"` values are
  treated as unset so a changed platform default reaches browsers that never
  made a choice.
- Documented the new location in the build notice, admin manual, release notes,
  and architecture settings table.

### Fixes
- Updated the analytics report test to expect the current six Skill DNA
  dimensions (the `leader` branch was added in 2.5.0).

## [2.5.1] - 2026-11-08

### Licence compliance
- Pinned Redis to `7.2-alpine` (BSD-3-Clause). Redis 7.4+ is RSALv2/SSPLv1 and
  is not a drop-in replacement without a licence review.
- Replaced `mysqlclient` (GPL-2.0) with MIT-licensed PyMySQL in the two web
  labs, and added SPDX GPL-2.0 headers to the Scapy-based PCAP generators with a
  documented mixed-licence exception.
- Removed the vendored Microsoft symbol table; the memory lab now generates it
  at image-build time from Microsoft's public symbol server.
- Pinned the third-party INetSim image to a reviewed digest and removed the
  breach-derived RockYou download from RangeBox.
- Rebuilt `THIRD_PARTY_NOTICES.md` and `THIRD_PARTY_LICENSES/`, corrected the
  psycopg and fpdf2 entries, and added the missing container, toolchain,
  vendored-binary, icon, and skill notices.
- Added `scripts/check-licences.py` and wired it into the quality workflow.

### About and build information
- Added an authenticated `/about` page with release, platform, branding,
  component, licence, and SBOM inventory.
- Added the generated `app/data/about` inventory, CycloneDX SBOMs, and
  `scripts/generate-about.py`.
- Documented the SWOCTS mark ownership and Avery Chaykoski design credit in
  `BRANDING.md`, the licence notices, and the About page.

### Privacy controls
- Admin accounts now default to privacy mode on when no explicit preference is
  stored.
- Usernames, emails, display names, and student IDs are masked consistently in
  admin tables, pending approvals, sessions, VPN peers, the user-details and
  edit-account dialogs, instructor tables, and activity actor names.
- Hovering or focusing a masked value reveals it. Administrators manage the
  current-browser toggle and the default for new admin browsers under
  **Admin > Settings > Security**.

### Course workspace cleanup
- Removed the Content, Achievements, and hidden Assignments panes from the
  course workspace. Overview, Feedback, and the instructor Analytics tab remain.
- Course links from an exercise now return to the course Overview.

## [2.5.0] - 2026-11-08

### Organizational course health
- Redesigned Academy → Courses around organizational course health: student
  satisfaction, instructor engagement, response rate, knowledge-check
  participation, and a prioritized action list.
- Added a private two-way feedback loop: students use the existing survey engine
  for a course check-in, instructors add coaching notes, and the summary
  aggregates check-ins, exercise pulse surveys, reactions, and coaching.
- Removed the public scoreboard from the course workspace. Detailed metrics
  remain private and descriptive; no ranking is shown.
- Added minimum-sample and data-source labels so a small response set is not
  presented as a trend.

### Optional knowledge checks
- Added optional exercise benchmarks with 2–3 randomized questions per attempt,
  unlimited re-attempts, explanations, and primary references.
- Added 10 certification-aligned lab banks and 11 track fallback banks, covering
  every exercise without making the check a gate.
- Added four benchmark achievements: Quiz Ace, Quiz Explorer, Quiz Scholar, and
  Quiz Comeback.
- Added quiz evidence to Cyber DNA (Builder and Explorer) and a Knowledge checks
  card on the profile.
- Added post-quiz experience ratings for satisfaction, relevance, usefulness,
  and ease of use; these feed the course health report.
- Added a CI validator for question banks and a documented expansion format.

### Certificates
- Added a server-rendered certificate PDF, copy-verification-link and LinkedIn
  share actions, a share panel, and Open Graph/Twitter metadata.
- Added a warning when a certificate still uses the login handle, with a link to
  set the printed name.
- Preserved earned certificates when bonus labs are added by excluding
  non-certificate labs from the level requirement.

### Labs and host validation
- Added the EXIF Metadata Investigation lab and beginner workbook.
- Certified Ubuntu 24.04 LTS for 2.4.1; 2.5.0 inherits the certified baseline.
- Fixed VPN forwarding by moving the VPN accepts into `DOCKER-USER`, added the
  missing Docker bridge UFW rule, and added the `ocr-network-tap` image.
- Raised the MS-SQL lab `max_connect_errors` threshold, corrected the remote
  credentials, and removed the trailing newline from the flag file.

## [2.4.1] - 2026-11-08

### Review remediation
- Rejected placeholder `JWT_SECRET` and `SETUP_TOKEN` values at startup.
- Added a shared security-headers snippet to the SPA entry point and deep-link
  fallback, including CSP, HSTS, frame, MIME, referrer, permissions, and robots
  controls.
- Made the installer copy the checked-in production Compose stack, aligned the
  systemd project name, and raised the start timeout.
- Made host isolation fail closed when firewall rules cannot be verified.
- Added the mobile notice/opt-in to exercise-attached RangeBox, a Close action,
  `100dvh`, and safe-area padding.
- Added a mobile drawer focus trap, skip link, contrast-safe navigation tokens,
  and a guest theme control.
- Moved RangeBoxHome onto the shared token palette and added a stop confirmation.
- Fixed the zero-evidence career recommendation and added evidence counts to
  practice affinities.
- Added CPU and disk headroom to RangeBox admission.
- Removed scope tokens from logs.
- Refreshed manual screenshots, publication labels, sizing guidance, VPN key
  guidance, and the architecture diagrams.
- Added CI regression checks for placeholder secrets, SPA security headers,
  local documentation assets, and RangeBox spawn-lock serialization, plus an
  optional deployment UI smoke workflow.
- Added a sticky Briefing / Targets / Flag / Hints jump bar to the mobile
  Active Lab.
- Added generated `Workbook/COVERAGE.md` from lab metadata and a CI check that
  it stays current.
- Configured the scheduled UI smoke workflow against the public production URL
  with a dedicated smoke account.

### Patch release
- This patch follows the 2.4.0 feature release and contains the security, mobile, capacity, and documentation remediation above.
- Verified a database restore into a temporary database and a production reboot
  with `ocr-platform.service` active and all containers healthy.

## [2.4.0] - 2026-11-08

> **Tag note:** the legacy history already contains published `v2.2.0` through
> `v2.3.2` tags. This release uses `v2.4.0` so no existing tag is moved.

### Branding
- Rebranded the user-facing platform as **SWOCTS Cyber Range** with the SWOCTS
  crest as the primary mark and title.
- Added **Powered by OpenCyberRange** attribution with the OpenCyberRange shield
  across the sidebar, login, footer, certificates, emails, PDF reports, and
  documentation.
- Updated MkDocs site names, logos, favicons, and copyright lines, plus the
  frontend title, favicon, and meta description.
- Kept internal package names, API paths, data formats, environment variables,
  and upstream attribution unchanged for compatibility and licensing.

### Learner profile and career discovery
- Split the profile into five focused tabs: **Overview**, **Skill tree**,
  **Learning record**, **Account**, and **Security & privacy**. The selected tab
  is kept in the URL.
- Added a visual **skill tree** to the Skill tree tab, built from the five Cyber
  DNA trait scores, with branch scores, evidence cards, and next steps.
- Added **Practice affinities** to Cyber DNA: positive, evidence-based role
  families for Offensive Security / Penetration Testing, Defensive Security /
  SOC, DFIR / Investigation, and Security Leadership / Education.
- An offensive-security affinity is recognised from completed web, exploitation,
  privilege-escalation, post-exploitation, and credential-attack labs, with
  supporting reconnaissance and enumeration evidence. It is framed as practice,
  not a job label, certification, or testing authorisation.
- Added development-only **career discovery profiles** and a dossier exporter.
  `seed_career_profiles.py` creates a well-versed learner, a starting learner,
  and a career-changer, then exports JSON, Markdown, and printable HTML with
  Cyber DNA, learning evidence, reflection questions, and external resources.
- Added external references for MalOps, Hack The Box Academy, PacketLabs,
  Cisco Networking Academy, and LabShock for IoT/OT training. Links are
  references only; third-party content is not copied or reproduced.

### Admin navigation
- Renamed the admin **Monitoring** tab to **Live activity** in the sidebar and
  panel heading. The tab still holds Sessions, VPN Peers, and the Activity Log,
  and `/admin?tab=monitoring` and the legacy sub-tab links are unchanged.

### RangeBox
- Moved the standalone RangeBox launcher and viewer from the student dashboard
  to its own **RangeBox** tab in the sidebar.
- The tab shows the number of deployed boxes and refreshes it immediately after
  launch or stop. A box is counted from container creation, so the meter does
  not briefly read zero while the desktop is starting.
- RangeBox status now waits for the VNC port before reporting ready, and the
  desktop retries the first connection if websockify is still starting.
- Added `websocket-client` to the backend requirements so the Level 4 RangeBox
  stress test can run, and made its pre-spawn and VNC connect steps wait for the
  desktop to accept connections.

### Mobile student shell
- Added automatic phone-width detection and a dedicated mobile shell: a compact
  top bar, an off-canvas navigation drawer, and a bottom tab bar for Home,
  Exercises, RangeBox, Courses, and Profile.
- The drawer closes on navigation, the backdrop, or Escape, and the mobile shell
  keeps page-level horizontal overflow at zero.
- The embedded RangeBox viewer is replaced on phones with a desktop-recommended
  notice and an explicit full-screen opt-in.

### Events rename
- Renamed the user-facing **Competitions** area to **Events** across the
  sidebar, list, detail, registration, profile, and manuals.
- Added canonical `/events` and `/events/:id` routes. The existing
  `/competitions` routes redirect for older bookmarks, and the API/model names
  remain unchanged for data compatibility.

### Version policy
- Adopted **one platform release number** for this tree on 2.1.4; 2.4.0 continues the same policy. Community /
  Academic, Professional, and Enterprise are edition profiles, not three
  separate version lines. See `docs/decisions/0004-single-platform-release-version.md`.
- Kept Community / Academic 1.1.3 as the supported maintenance line for existing
  single-host installs.
- Described Enterprise as a **preview profile on the current release** until the HA workstream
  ships; the separate HA repository has its own version and compatibility
  statement.

### Course workspace and feedback
- Redesigned the Academy course page around **Overview**, **Content**,
  **Feedback**, and **Achievements**. The public scoreboard is no longer
  presented; scoring data remains available to private reports.
- Added a private two-way feedback loop: students use the existing survey engine
  for a one-minute course check-in, instructors add coaching notes, and the
  summary aggregates check-ins, exercise pulse surveys, reactions, and
  coaching. Existing pulse data feeds the metrics on first load.
- Added optional exercise knowledge checks: 2–3 randomised questions per
  attempt, unlimited re-attempts, explanations and primary references, four
  benchmark achievements, and Cyber DNA evidence. Ten certification-aligned
  lab banks plus track fallbacks cover every exercise. Post-quiz ratings feed
  course satisfaction, relevance, usefulness, and ease-of-use metrics.
- Added an EXIF metadata investigation lab with a safe evidence image, GPS,
  device, author, and free-text metadata, plus a full beginner workbook.

### Host OS validation
- Certified Ubuntu 24.04 LTS for 2.4.1 after WireGuard, firewall persistence,
  KVM, restore, and the full lab matrix passed on 24.04.5.
- Fixed VPN forwarding on hosts where Docker's per-network `DOCKER-FORWARD`
  drops shadowed the `FORWARD` ACCEPT rules. The accepts now live at the top of
  `DOCKER-USER`, and duplicate copies from concurrent startup workers collapse.
- Allowed the Docker bridge pool to reach the Peer Manager on TCP/5000 so the
  backend can re-apply VPN rules on UFW-enabled hosts after a reboot.
- Added the missing `ocr-network-tap` build context and wired it into the
  installer. Capture labs no longer spawn without a tap, and the tap and GRETAP
  mirrors share one TC filter so both receive traffic.

### Dependencies and maintenance
- Applied safe patch updates within declared ranges: FastAPI 0.162.2,
  SQLAlchemy 2.1.8, Pydantic 2.14.3, psycopg 3.3.8, Vue 3.5.45, Chart.js 4.6.1,
  marked 18.1.3, Vite 8.3.6, and globals 17.14.0.
- Confirmed `npm audit` reports 0 vulnerabilities and `pip-audit` reports no known
  vulnerabilities. Upgraded the frontend majors: Vue Router 5.4.0, ESLint
  10.14.0, `@eslint/js` 10.0.1, `eslint-plugin-vue` 10.12.0, and
  `vue-eslint-parser` 10.4.2.
- Reconciled `versions.yaml` and `docs/SUPPORTED-VERSIONS.md` with the installed
  backend and frontend dependency set.

### CI and security scanning
- CodeQL skips analysis on private development mirrors, where code scanning is
  unavailable without GitHub Advanced Security. The public canonical repository
  continues to run it.
- Trivy always runs and uploads a SARIF artifact, but uploads to code scanning
  only where that feature is enabled.
- Removed new CodeQL findings from the career-profile seed and test fixtures.

### Reliability
- Fixed the instructor and admin dashboard Pulse chart on PostgreSQL. The
  `date_trunc` bucket expression is now identical in `SELECT` and `GROUP BY`,
  so PostgreSQL no longer raises a grouping error for `/api/dashboard/instructor/pulse`.
- Repaired double-encoded UTF-8 in user-facing text. The profile avatar-border
  label now shows `Solid · Blue` instead of the old double-encoded middle dot, and dashes,
  ellipses, multiplication signs, and bullets render correctly across the
  profile and admin views.

### Operations
- Added `scripts/status-dashboard.py`, a small API-based dev/prod status
  dashboard. It checks `/api/version`, `/api/setup/status`, and the SPA index,
  writes HTML/Markdown/JSON snapshots, and never logs in or reads learner data.
- Added generated deployment status snapshots under `docs/`.

### Reporting and navigation
- Restored **Reports & analytics** to the sidebar after the link was dropped in
  the Skill DNA navigation change. Administrators see it in the **Admin**
  section; instructors see it in the **Instructor** section. It opens `/reports`
  as a separate route, so the Admin tab is preserved.
- Restored the **Surveys** link for instructors and administrators. Both routes
  existed but had no visible navigation entry.
- Updated the admin guide, navigation guide, instructor report guide, README,
  and analytics documentation for the reporting entry point.
- Added reusable screen-reader-only styles and a caption for the reports table,
  so visually hidden labels stay hidden and table structure is announced by
  assistive technology.
- Report export audit records now include the export scope, and PDF exports also
  record the course count.

### Administration
- Added **Admin → Users → Import / Export Users**: portable user JSON export,
  preview-before-import, optional update of matching usernames, and optional
  avatar export.
- User imports now never overwrite an existing administrator. The signed-in
  administrator is protected by user ID and other administrators are skipped
  with a warning.
- Added **Admin → System → Backups → Restore from another system**: upload a
  plain `.sql` snapshot and restore it or stage it as a local snapshot. Uploads
  are administrator-only, extension-checked, and capped at 512 MB.

### Privacy and security
- Every data export now requires a reason of at least five characters. The
  reason, exporter, format, and scope are written to the audit log.
- Applied the reason requirement to user, activity-log, backup-download,
  learning-report, course/student/assignment-report, and exercise/stress-test
  exports. Self-service account and transcript exports record fixed purposes.
- Export responses use `Cache-Control: no-store`; administrative user exports
  embed `reason` and `exported_by` in the JSON.
- Added `docs/PRIVACY-AND-DATA-DELETION.md`, `SECURITY.md`, OWASP evidence, and
  admin-guide coverage for user migration, cross-system restore, and export
  accountability.

## [2.1.4] - 2026-11-05

### Reporting
- Added the **skill tree radar** to Learning reports. The chart maps assigned and
  completed exercises across the five Skill DNA branches: Explorer, Builder,
  Defender, Investigator, and Leader.
- Added an **All courses** view plus a per-course scope selector, with an
  accessible table fallback beside the chart.
- Extended CSV export with per-course skill-tree mixes and added a skill-tree
  coverage table to the PDF export.
- The reporting API now returns a `skill_tree` object on each course row and in
  report totals.

### Notes
- The radar describes the **mix of exercises**, not learner scores. Completed
  exercises are distinct exercises with at least one completion.
- Learner-level and cohort competency radar remain planned.

## [2.1.3] - 2026-11-05

### Learner profile
- Added **Skill DNA**: five activity-based traits (Explorer, Builder, Defender,
  Investigator, Leader), a class, a tier, and a certification alignment card on
  the profile.
- Added achievement **titles**. Unlocked titles can be equipped or cleared; the
  class title returns when no achievement title is equipped. Hidden titles stay
  secret until unlocked.
- Added the **Title collection** and the equipped-title badge on the profile.
- Added explicit course, competition, advanced-lab, and teaching signals to the
  Leader trait.
- Added the metric model in `docs/SKILL-DNA.md`.

## [2.1.2] - 2026-11-05

Maintenance release for the Professional line.

### Admin user management
- The Users table shows the last sign-in time, with a relative label and the
  exact timestamp on hover.
- Added filters for status, role, last sign-in window, and VPN registration,
  plus a sort control, result range, clear-filters action, and empty state.
- Role and account status are separate columns; the table has accessible
  headers and a stacked layout on narrow screens.

### Reliability
- Rate limiting now degrades to in-process limits when Redis is unavailable
  instead of returning HTTP 500 on login.

### Design and release
- Added the OpenCyberRange Design Tester skill for light/dark, layout, filter,
  and accessibility reviews.

## [2.1.0] - 2026-11-04

### Login experience
- The login preview shows a sample learner certificate and SWOCTS branding, with
  links to the SWOCTS website and LinkedIn page.
- The exercise like/dislike control now sits at the top of the active exercise
  instead of below the scenario and flag form.

### Admin experience
- The admin user record preview now has an account hero, learning summary,
  searchable completion evidence, active-session cards, and a clear separation
  between read-only review and destructive resets.
- The edit-user dialog now groups identity, access, and password recovery, with
  keyboard-visible focus, inline help, and mobile layouts.
- Admin password reset is a separate privileged action: the admin must
  re-authenticate, the target's sessions are revoked, a password change is
  forced, and the action is audited. The general profile update endpoint now
  rejects password changes.

### Learning and career guidance
- Each track now shows a certification pathway panel with entry, core, and
  advanced vendor certifications, role direction, and links to the Security
  Certification Roadmap, the CISO MindMap 2026, and SWOCTS resources.
- The community/academic backlog records the CISO MindMap-informed curriculum
  breadth and the in-workspace exercise brief pop-out.

### Security
- Serve a deny-all `robots.txt`, send `noindex`/`nofollow` metadata and
  `X-Robots-Tag`, and return `403` to known search and AI crawler user agents.
- Preserve an upstream `X-Forwarded-Proto` so certificate and mail links keep
  the public HTTPS scheme behind a TLS-terminating proxy.
- Document Nginx Proxy Manager WebSocket, SSE, upload, forwarded-header, and
  crawler settings in `docs/REVERSE-PROXY.md`.

### 2.x feature scope
- Reporting, learning analytics, cohort analysis, competency evidence, and
  survey insight are the active Professional feature workstreams. The five
  Professional priorities are defined in `docs/PROFESSIONAL-PRIORITIES.md`.
  Multi-host HA, SSO, multi-tenancy, LMS integration, and compliance reporting
  are Enterprise 3.0; see `docs/V2-PROGRAM-CHARTER.md`,
  `docs/V3-PARKING-LOT.md`, and `docs/V3-HA-LAB-POOL.md`.
- The OWASP Top 10 is the 2.x security baseline for the interface, data, and
  delivery process, with required tests and a documented exception process. See
  `docs/V2-SECURITY-OWASP-TOP-10.md`.

### 2.x analytics and reporting
- Learning hours: tracked time on completed exercises, with bounded session
  time for started exercises that have no completion, shown in student and
  course analytics and in the cross-course report.
- Per-exercise like/dislike feedback for learners, aggregated as likes,
  dislikes, and positive rate in course analytics and reports. Learner identities
  are not shown in the aggregate views.
- Global achievements for learning hours (1, 5, 15, and 30 hours) and sign-in
  streaks (3, 7, and 30 consecutive days).
- Cross-course report PDF export, alongside the existing CSV export.
- Optional competition event marks, validated and stored with the same image
  safety rules as sponsor logos.
- Login now records a UTC calendar-day streak without changing the
  authentication decision path.

### Carried forward from 1.1
- SMTP settings in Admin → Settings → Email, including a save-then-test flow.
- Registration email for new accounts, with separate approved and pending-approval messages. The registration form exposes it as an opt-in checkbox with transactional-email privacy language.
- Profile email preferences in Privacy and data, with PIPEDA consent withdrawal language and an auditable consent version/timestamp.

### Maintenance and fixes
- Exercise catalogue and exercise panel responsive pass: visible Completed,
  In progress, Next up, and Locked labels; a retry state when a track fails to
  load; a real keyboard toggle for level headers instead of nested buttons;
  mobile-safe action rows and active-lab headers; and reduced-motion support.
- Fresh installs now include the Redis rate-limit service, and existing
  deployments receive a Redis override during update.
- Public `GET /api/version` and a footer build-version label.
- Certificate verification now rejects non-ASCII digits, emoji, kanji, whitespace, and malformed IDs before any database lookup.
- Documentation now records the Ubuntu 22.04 baseline for 1.1, the Ubuntu 24.04 target for 2.0, the v3 multi-host lab pool plan, and the 2.x program charter.

## [1.0.0] - 2026-11-04

First supported self-hosted teaching release.

### Learning and recognition
- Certificates with selectable designs, verification links, QR codes, and SWOCTS trust marks.
- Certificate achievements are scoped to the certificate's level, course, or related competition.
- Profile course-achievement summaries grouped by course, with competition and range-wide badges separated.
- Celebration Wall avatars, profile photos, and configurable avatar border styles and colours.
- Competition-specific achievements, including participation, first blood, clean sweep, perfect event, and placements.
- Multi-sponsor competitions with Gold, Silver, and Bronze tiers, descriptions, website links, and uploaded logos.

### Teaching and administration
- Course enrollment, invite codes, scoreboards, achievements, and PDF reports.
- Exercise completion matrix redesigned as a course-by-level progress view.
- Activity-log export and audited clearing.
- User transfer, account erasure, suppression-ledger support, and personal-data export timestamps.
- Persistent database snapshots with daily automatic collection and 30-day retention.
- Snapshot heatmap now reflects actual snapshot files rather than audit events.

### Security and accessibility
- Unicode-aware password policy with control-character rejection.
- Server-side avatar and sponsor-logo validation with size and dimension limits.
- NFKC-normalised, case-insensitive course invite-code lookup.
- Accessibility improvements across progress bars, password controls, admin selects, and track rows.
- Onboarding tour shown once per user rather than on every login.

### Fixed
- Profile summary JSON serialization failure for certificate achievements.
- Celebration Wall avatars missing from the public payload.
- Personal-data panel permanently showing "Checking your last download…" with no prior export.
- Snapshots disappearing after backend container recreation.
- Certificate achievements leaking awards from unrelated exercises, courses, or events.

## [Pre-1.0]

Earlier development builds established the lab catalogue, WireGuard access, Docker lab orchestration, curriculum, authentication, MFA, privacy tooling, and deployment automation. They are superseded by 1.0.0.
