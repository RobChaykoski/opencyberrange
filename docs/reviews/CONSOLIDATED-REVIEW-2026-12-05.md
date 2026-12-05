# Consolidated Review — reconciliation at 5.65.0

| | |
|---|---|
| Received | 5 December 2026 |
| Reviewer | Rob Chaykoski (advisory engagement, read-only) |
| Engagement window | 20 November – 5 December 2026 |
| Versions reviewed | 5.35.0 – 5.63.14 |
| Verified against | `v5.65.0` / `5c573d9c` on 5 December 2026 |
| Status | Original preserved below; reconciliation added by the platform team |

## Why this page exists

The summary was written against **5.63.14**. Two releases landed after it
(5.64.0, 5.64.1) plus 5.65.0, and several P0/P1 items in it were closed in that
window. Keeping only the original text would re-open work that is already done,
and keeping only a corrected list would lose the reviewer's reasoning. So the
original is reproduced verbatim and a verified status table sits above it.

Verify the live state before acting on any row: this table is a snapshot at the
commit named above.

## Status at a glance

| # | Item from the summary | Summary said | At 5.65.0 | Evidence |
|---|---|---|---|---|
| P0-1 | `supply_chain.py` does not cover `app/` source | Open, P0 | **Fixed** (5.64.0) | `scripts/supply_chain.py`: `COVERED_DIRS = ["platform/backend/app", "platform/backend/alembic", "platform/frontend/src"]`; lock covers 892 files |
| P0-2 | Flags and answer keys in the public repo | Open, P0 | **Partial** | `scripts/audit_flag_exposure.py --fail-on-leaks` runs in `quality.yml` and reports 0 leaked answers; 73 labs rotate per session, 69 labs still carry static flags and lack tool metadata (`docs/lab-tools-baseline.txt`); `WorkbookAnswers.vue` holds only learner-authored evidence |
| P0-3 | Entity, insurance, AUP/ToS, minors' privacy | Open, P0 | **Open** | `docs/LEGAL-READINESS.md` is a checklist, not a legal position; `docs/TRACKED-EXCEPTIONS.md` LG-03/LG-04 open |
| P1-1 | Wiki split-origin default | Open, P1 | **Open** | `WIKI_COOKIE_DOMAIN` defaults to `""` (same-origin) in `platform/backend/app/config.py`; RB-06 remains Partial |
| P1-2 | IP validation before privileged `sh -c` | Open, P1 | **Fixed** (5.64.0) | `docker_manager.py` imports and uses `require_ip_literal` (WireGuard client/server at lines 2487-2488, GRETAP and transport probe elsewhere) |
| P1-3 | `GDG-Deploy.sh` scopes, tag, SSH | Open, P1 | **Open** | `GCP_SSH_SOURCE` defaults to `0.0.0.0/0` (line 40, applied at 152), `REPO_REF` defaults to `main` (line 42), instance created with `--scopes=cloud-platform` (line 180) |
| P1-4 | Deploy leftovers (prerelease filter, session guard, IPv6, digest pin) | Open, P1 | **Partial** | Live-session guard present in `scripts/deploy-updates.sh` (lines 217-233, `--force` override); egress IPv6 guard and digest-pin warning added in 5.64.0; confirm the prerelease-tag filter in this legacy script before closing |
| P1-5 | Shared-computer session controls | Open, P1 | **Open** | No idle-lock or short-session option found in frontend or backend; AR-02 accepted in `docs/TRACKED-EXCEPTIONS.md` |
| P2-1 | `Admin.vue` monolith (17,387 lines) | Open, P2 | **Improved, open** | 15,785 lines / 584 KB with 11 async components (AR-01 accepted) |
| P2-2 | Backend router diet | Open, P2 | **Open** | `admin.py` 4,920 lines / 195 KB, `docker_manager.py` 4,089 lines / 202 KB, `auth.py` 2,731 lines / 114 KB |
| P2-3 | SSO MFA policy decision | Open | **Open** | Listed as a pending decision in `.opencode/bootstrap.md` |
| P2-4 | Community files | Partly open | **Mostly done** | `GOVERNANCE.md`, `CITATION.cff`, CLA checkbox, key rotation/revocation, Action SHA pinning shipped; per-release deliverables consolidation still open |

### What this changes for the P0 plan

The summary's "about one week of engineering" assumed three P0 items. Two of the
three are now closed or reduced:

1. **Supply chain (P0-1)** — closed. Re-run `python scripts/supply_chain.py
   --verify` on the next release to confirm the lock still matches.
2. **Flags (P0-2)** — reduced but not closed. Remaining work is the 69 static
   labs and their missing tool metadata, not a repo-wide answer-key leak.
3. **Legal and entity (P0-3)** — unchanged and still the real gate: it blocks
   pilots and the CanCode 5.0 route, and no code change moves it.

## Follow-ups this review generates

- Decide the wiki split-origin default for internet-facing installs (RB-06,
  bootstrap blocker).
- Add shared-computer controls: idle lock, short-session option, autocomplete
  hints (AR-02).
- Harden `GDG-Deploy.sh`: tagged ref, narrowed scopes, restricted SSH source.
- Confirm the prerelease-tag filter in `deploy-updates.sh` and record it.
- Remove the last static lab flags and backfill `lab-tools.yaml` for the 69 labs
  in `docs/lab-tools-baseline.txt`.
- Keep the legal/entity track visible in `docs/TRACKED-EXCEPTIONS.md` until an
  entity exists.

---

## As received

> OpenCyberRange: Consolidated Review Summary
>
> Rob Chaykoski, github.com/robchaykoski/opencyberrange (SWOCTS Cyber Range).
> Advisory engagement, read-only, Nov 20 to Dec 5, 2026. Repo versions reviewed: 5.35.0 through 5.63.14.
> All findings are advice; no code was modified.
>
> Executive summary
>
> The platform improved materially across every layer during the engagement, and several of the highest-risk findings were fixed and verified mid-engagement. The codebase's security fundamentals (authorization service, tenant RLS, SSO, lab containment) are stronger than any self-hosted peer reviewed in the landscape comparison. What remains open is a short list: two supply-chain gaps, answer-key removal, one config flip, one three-line root-sink guard, and the legal and entity track that gates pilots more than code does. The strategic picture: the global market competes on content volume and measurement, none of the self-hosted peers competes on trust, pedagogy, or K-12 safety, and Canada's CanCode 5.0 plus CyberTitan give this project a funded, structured route into exactly the market it is already built for.
>
> Outcomes (verified fixed during the engagement)
>
> - `upgrade-from-backup.sh` trust chain (was: no verification on the disaster-recovery path): now fetches the newest stable release tag, proves the signing key against the pinned key, and verifies the tag before checkout.
> - `manage-users.sh` (was: plaintext password logging, no session invalidation, no audit): now a thin wrapper over `app.scripts.manage_users` with Argon2id, session revocation, and security-event audit.
> - SPA CSP hardened: `script-src` with a hash instead of `unsafe-inline`, no `unsafe-eval`; `frame-ancestors` wildcard removed; per-tool CSP snippets for CyberChef, KasmVNC, LTI frames.
> - Body-size limits scoped: 520MB only on the restore endpoint; per-route limits in the app layer including chunked bodies.
> - Wiki token protection: HttpOnly wiki cookie that JavaScript never touches, legacy cookie cleanup, dynamic `frame-ancestors` from the backend; the split-origin scaffolding is complete end to end (nginx map, header plumbing, runtime base URL).
> - RangeBox: single-use short-lived WebSocket tickets, read-only impersonation enforced inside the WS handler, handshake rate limiting.
> - Auth flow: single-flight refresh, step-up reauth event, impersonation expiry auto-exit with session restore, login-loop guards, stale-chunk deploy recovery.
> - Backend primitives: Trojan-Source-aware Unicode validation, FORCE ROW LEVEL SECURITY with trigger-derived tenants on 50+ tables, Pillow re-encoding of uploaded images, token-gated setup wizard with advisory lock, zip-slip-safe lab uploads, trusted-proxy-aware rate limiting with Redis shipped in `.env.example`, network access allow/deny policy, flag rotation safety analysis.
> - Backup and restore integrity: the encrypted backup includes the platform `.env` (and therefore the Fernet key), so SSO secrets survive a restore.
> - Build hygiene: `vue-eslint-parser` to devDependencies, bundle-size CI gate, i18n extraction gate.
> - Community infrastructure already present: dependabot, renovate, issue templates, `.well-known/security.txt`, OpenSSF Scorecard workflow, CodeQL, Trivy, dependency audit, published release signing keys, and a docs tree covering ADRs, monitoring, accessibility, browser matrix, repository hygiene, supported versions, upgrade waves, deployment runbook, backup security, restore drills, tenant isolation status, and tracked exceptions.
>
> Key risks (open, ranked)
>
> 1. `supply_chain.py` coverage gap: `COVERED_FILES` excludes core `app/` source, so main-branch deploys verify scripts but not the application code they deploy.
> 2. Flags and answer keys in the public repo: a pilot blocker. `WorkbookAnswers.vue` was verified to hold only student-authored evidence, so this is a lab-content remediation.
> 3. Wiki same-origin default: a workbook compromise can read SPA tokens until the (already-built) split origin becomes the default for internet-facing installs.
> 4. Root-equivalent shell sink without input validation: `_setup_gretap_mirror` interpolates `client_ip` from the database into a privileged host container's `sh -c` script. Server-generated today, so defense in depth rather than an exploit, but one corrupt row away from host command execution.
> 5. `GDG-Deploy.sh`: over-broad `--scopes=cloud-platform`, deploys from main not a tag, SSH defaults to `0.0.0.0/0`.
> 6. Legal and entity gap: no incorporated entity, insurance, AUP/ToS for attack content, or complete minors' privacy posture. This gates pilots more than any code finding.
> 7. Shared-computer sessions on classroom machines: 24-hour token plus 30-day refresh with no idle lock or short-session option.
>
> Priorities
>
> P0: before any production pilot (about one week remaining)
>
> 1. Extend `supply_chain.py` coverage to `backend app/` source.
> 2. Move lab flags and workbook answer keys out of the public repository.
> 3. Legal foundation: incorporation and insurance, AUP/ToS, minors' privacy (provincial statutes, Quebec Law 25 if applicable), breach readiness. The entity is also a prerequisite for the CanCode opportunity below.
>
> P1: 30 days
>
> 1. Flip the wiki split-origin to default for internet-facing installs (config plus docs; scaffolding done).
> 2. `ipaddress.ip_address()` validation before any value enters a privileged `sh -c` string in `docker_manager.py`; same guard on the RangeBox transport probe.
> 3. `GDG-Deploy.sh`: tagged releases, narrowed scopes, restricted SSH.
> 4. Deploy leftovers: prerelease tag filter in `deploy-updates.sh`, session guard before rebuilds, IPv6 egress rules, digest-pin the egress image, TLS expiry coverage.
> 5. Shared-computer session controls at login (idle lock, short-session checkbox).
>
> P2: 60 days, maintainability and hygiene
>
> 1. `Admin.vue` tab extraction (17,387 lines; already has 11 async components, so this is maintainability, not performance); backend router diet (`admin.py` 200KB, `docker_manager.py` 206KB, `auth.py` 116KB).
> 2. RBAC leftovers: TA course-scope gap, YAML-vs-DB role drift, break-glass self-approval, dead `is_admin` check.
> 3. Compose validation at import time plus a security event on rejection.
> 4. Frontend small fixes: guarded `JSON.parse` in the router guard, `api-instance` instead of raw `fetch` in impersonation exit, explicit `sourcemap: false`, drop `X-XSS-Protection`, narrow `frame-src`.
> 5. SSO decisions: MFA policy for SSO-linked accounts (challenge, or per-provider "counts as MFA" flag), exact-match directory group mapping, verify LTI `target_link_uri` same-origin and JWKS TLS gating, hash-pin the client-side wstunnel download.
> 6. Community files: `CODE_OF_CONDUCT.md`, PR template, SBOM per release, cosign image signing, README demo surface, Discussions, `FUNDING.yml`, CLA grantee entity, `GOVERNANCE.md`, `CITATION.cff`, Actions pinning.
> 7. Process: consolidate 60+ per-release deliverables docs into the CHANGELOG record.
>
> Opportunities
>
> Product gaps in the current landscape (where peers are weak and OCR can lead)
>
> 1. SIEM in the loop: the dominant 2026 theme is attack-to-detection (Atomic Red Team into Wazuh/Elastic, watch event IDs, write the rule). Peers ship SIEM nodes but leave detection work ungraded. A Wazuh sidecar where the "flag" is a correct detection, scored by the existing grading machinery, is the highest-fit new capability.
> 2. Red-vs-blue team ranges: identical per-team environments with head-to-head scoring (Spar's model). OCR's per-user isolation already does the hard part.
> 3. Purple-team correlation timeline: red actions and blue detections on one shared timeline from existing `activity_events` telemetry. Almost no self-hosted platform has it.
> 4. MCP and agentic AI security labs: prompt injection through poisoned documents or tool results, exploit-and-defend format. The fastest-growing 2026 skill category, and OCR's exact-match grading philosophy (verifiable evidence, no claimed success) maps directly onto it.
> 5. Rapid CVE-replay pipeline: ~40,000 CVEs in the first half of 2026 with AI accelerating discovery; a documented "CVE to lab in 48 hours" template would be a claim nobody in the self-hosted tier can match.
> 6. Smaller items: Windows/AD attack-and-detect depth (dockur/windows), freeze/pause labs for school scheduling, ARM64 builds for minimal hardware.
>
> Positioning: what nobody in the space does well
>
> 1. Platform security as a feature: peers ship default credentials and unaudited infrastructure; OCR's review trail is the differentiation. Publish the threat model, hardening guide, and Scorecard badge as marketing.
> 2. Assessment validity: static flags leak through class group chats everywhere; per-session rotation and evidence-based grading are buying criteria for schools that no competitor advertises.
> 3. The non-expert instructor: every peer assumes a security engineer or a hobbyist; the Grade 10 teacher with prebuilt classes, workbooks, and standards mapping is OCR's uncontested segment.
> 4. Privacy as a deployment property: self-hosted with minors excluded from analytics by default is a procurement answer the cloud platforms cannot give.
> 5. Bilingual content: the entire ecosystem is English-only; French localization plus AODA compliance owns a segment structurally ignored globally.
>
> Global market context
>
> The market consolidated in 2025-2026 (HTB acquired LetsDefend; Cyberbit absorbed RangeForce) and split into four tiers: individual self-paced ($14-25/month, TryHackMe/HTB/CyberDefenders), enterprise skills (Immersive, Cyberbit; quote-based, sold on measurement and Forrester standing), certification weight (SANS, OffSec), and content-neutral event platforms (CTFd, CTF-Hub). Buyers pay for measurement, not content. OCR cannot win on volume or cloud convenience but occupies a niche none of them occupy: curriculum-first, instructor-led, self-hosted range with institutional governance. Honest gap: blue-team simulation depth, which is also where the market is growing.
>
> Canada specifically
>
> - CanCode 5.0: $30M over 2026-2028 for not-for-profits delivering digital skills (explicitly including cybersecurity and AI) to K-12 students and teachers; 1.1M students, 76,000 teachers, priority on underrepresented and rural/remote/northern groups; official languages is an assessed factor. Eligibility requires a not-for-profit corporation, which makes entity formation the gate. OCR's instructor kits, accommodations, inclusivity docs, and French potential map directly onto the merit criteria.
> - CyberTitan pipeline: ICTC's CyberTitan (1,200+ students annually, CSE-supported, CyberPatriot-style Windows/network defense) is the natural alignment for the winpt track: "CyberTitan practice environment" as a product pitch. CyberTitan's sponsors (Field Effect, ChatterHigh, NRC) are the partner shortlist.
> - Data residency as a procurement weapon: TryHackMe, HTB, and Immersive are UK/US cloud; Canadian boards face PIPEDA and provincial student-privacy constraints. "Student data never leaves your infrastructure" is an answer none of them can give; the same argument sells federally and in Quebec (Law 25).
> - Local anchors: St. Clair College (capstone/co-op content contributions under the CLA), the DevFest Windsor-Essex partnership already proven, FedDev Ontario as a regional funding layer.
> - Rural and northern fit: the one-modest-box deployment model and offline wiki/tools suit divisions that cannot ship a rack.
>
> Reference: findings by area
>
> Shell scripts (12 audited)
>
> `deploy-updates.sh` signature order correct but prerelease tag hole and env-overridable fingerprint; `harden-lab-egress.sh` no IPv6 rules, unpinned image; `setup-range-server.sh` excellent, Peer Manager runs as root; `install-platform.sh` POSTGRES_PASSWORD fallback and invalid Fernet fallback; `deploy-inplace.sh` compliant, best path; `GDG-Deploy.sh` scopes/tag/SSH findings; `supply_chain.py` fails closed but excludes `app/` source; `setup-wstunnel.sh` clean; `upgrade-from-backup.sh` and `manage-users.sh` fixed and verified; fetchers, provisioners, cert generation, `backup-production.sh` clean (GPG encryption default).
>
> Frontend (two passes)
>
> Fixed: CSP hash-based scripts, frame-ancestors, body-size scoping, bundle and i18n gates, wiki HttpOnly cookie, RangeBox WS tickets, reauth flow, chunk-reload recovery, per-tool CSP snippets, nginx named-location redirect fix. Open: wiki same-origin default, `Admin.vue` maintainability, shared-computer controls, router guard `JSON.parse`, small header nits. Exemplary: axios interceptor design, utils (markdown choke point, `safeHttpUrl`, roles, `chunkReload`, `wikiAuth`), impersonation flow.
>
> Backend
>
> Security primitives (`input_safety`, `tenant_rls`, `image_validation`, `ratelimit`, `request_limits`, `network_access`, `flag_rotation`, setup wizard) are the strongest layer; compose validator enforced at spawn with `cap_add` and device allowlists; lab upload zip-safe; RangeBox auth careful. Open: GRETAP IP validation, import-time compose validation, RATELIMIT storage confirmation (shipped config is correct). Monoliths tracked for diet.
>
> SSO stack (line-level pass, no exploitable finding)
>
> Anti-takeover account linking (subject-keyed, admin-refusing, verified-email-only, never-admin provisioning, directory roles capped at instructor), OIDC PKCE with HS* refusal, SAML strict mode with AuthnRequest binding, LDAP filter escaping with plaintext refusal, atomic single-use flow state, LTI 1.3 with deployment and message-type checks. Decisions: MFA-on-SSO policy, group-match strictness; verify items: LTI `target_link_uri`, JWKS TLS gating.
>
> WireGuard, scheduler, mail
>
> Clean. Notes: client-side wstunnel hash pinning; startup warning when SMTP security "none" is selected.
>
> Licensing and legal (standing track)
>
> Source-available under PolyForm Noncommercial with dual copyright (Lewis Heuermann, Robert Chaykoski); recommended AGPL-3.0-or-later plus CC BY-SA 4.0 with dependency audit first; entity, insurance, trademark, AUP/ToS, minors' privacy, breach runbook, HECVAT/DPA templates already drafted; certificate wording and Kali trademark reviewed.
>
> Not yet line-level reviewed
>
> Evidence and competency services, `production_control`, usage, PDF/report generators. Based on observed discipline, unlikely to hold findings beyond the primitives layer's guarantees.
>
> Bottom line
>
> Remaining engineering risk is about one week of work (P0) plus a 30-day hardening list; nothing found requires architectural change. The strategic position is the stronger story: the self-hosted range ecosystem competes on lab variety and loses on trust, pedagogy, and safety, and OCR holds the strongest hand in exactly those three. Entity formation unlocks the two highest-leverage moves available: pilot legal coverage and a CanCode 5.0 application with CyberTitan-aligned content.
