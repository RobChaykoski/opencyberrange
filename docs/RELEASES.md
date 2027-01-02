# Release tags

This page maps the tags in the repository to the release they actually
represent. It exists because the history contains several naming eras.

## Release preparation checklist

Run from the repository root before tagging:

Step 0: the checklist is for the machine doing the tag, not for the deployed
hosts. Deploying a tag is a layout decision:
- in-place host (`platform/docker-compose.prod.yml` present, no root
  `docker-compose.yml`): `bash scripts/deploy-inplace.sh` — no sudo; it verifies
  the tag and lock, backs up, tags rollback images, rebuilds, refreshes changed
  lab images. `deploy-updates.sh` detects this layout and hands over to it, so
  the older command works too.
- split layout (root `docker-compose.yml`): `sudo bash scripts/deploy-updates.sh`.

0. `python scripts/release-preflight.py` — fails unless the tree is clean, the
   version strings agree, the lock names the release and verifies against the
   pinned key, the integrity manifest is current, and CI for HEAD is green.
   `--skip-ci` is for a dry run, never for a real tag.
1. Bump the version in `versions.yaml`, `platform/backend/app/version.py`,
   `platform/frontend/package.json`, and the manual pages.
2. `python scripts/supply_chain.py --update`
3. `python scripts/generate-integrity-manifest.py`
4. `python scripts/supply_chain.py --update`
5. Run `python scripts/generate-integrity-manifest.py` twice and confirm the
   file hash is unchanged between runs.
6. On development, run `docker exec -i ocr-backend python - < scripts/check-tenant-isolation.py`
   and confirm `PASSED`.
7. Sign the lock, verify it, then create and push the signed tag.
8. The **Publish release** workflow runs on the tag push, re-verifies the signed
   tag, version agreement, lock, and runtime integrity manifest, and publishes
   the GitHub Release from the matching `CHANGELOG.md` section plus the standard
   install, upgrade, known-issue, and rollback links. Confirm the release at
   <https://github.com/RobChaykoski/opencyberrange/releases> and check that the
   workflow run is green. To backfill a tag from before the workflow existed,
   run `python scripts/release_notes.py --tag <tag> --output <file>` and
   `gh release create <tag> --verify-tag --latest --title "SWOCTS Cyber Range <version>" --notes-file <file>`.

Any commit — not only a release — that changes a file under
`platform/backend/app`, `platform/backend/alembic`, or `platform/frontend/src`
must run step 2 in the same commit. CI verifies the lock on every push; the
first Quality run after 5.65.2 failed because an application change landed
without it.

Steps 2 and 3 order matters: the manifest copies the lock's `release` field.
Releases 5.46.0 and 5.46.1 skipped step 3, so the committed manifest still said
`5.45.0` and the CI integrity gate failed.

## Release 5.65.106

| Tag | Release | Status |
|---|---|---|
| `v5.65.106` | SWOCTS Cyber Range Release 5.65.106 | Serialize multi-worker database startup under an advisory lock, remove the `CH_WAF01` workbook link warning, and make the MkDocs link checker reject relative links that escape a site docs tree |

## Release 5.65.105

| Tag | Release | Status |
|---|---|---|
| `v5.65.105` | SWOCTS Cyber Range Release 5.65.105 | Optional BunkerWeb edge WAF assets and labs, Active Directory trust and GPO labs, GoPhish/vishing awareness labs, 2027 external-resource evaluation and companion guides, mobile UX improvements across platform, RangeBox, Workbook, and Manual-Lite, and log-noise/session-invariant fixes |

## Release 5.65.104

| Tag | Release | Status |
|---|---|---|
| `v5.65.104` | SWOCTS Cyber Range Release 5.65.104 | Restore the SPA login route alongside `public/login/` imagery, fix `/wiki/` auth redirects, and keep the wiki generator in sync |

## Release 5.65.103

| Tag | Release | Status |
|---|---|---|
| `v5.65.103` | SWOCTS Cyber Range Release 5.65.103 | OpenMetadata export bundle, optional advisory SOC copilot service and homelab guide, Nuclei scan planner, faster dashboards and reports, reconciled lab metadata, refreshed guest UI and manual screenshots, and WebP brand assets |

## Release 5.65.102

| Tag | Release | Status |
|---|---|---|
| `v5.65.102` | SWOCTS Cyber Range Release 5.65.102 | Correct desktop image selection for Malware/OT/Metasploit labs, lab tool audit quoting fix, KVM-aware lab harness, and live-memory test fix |

## Release 5.65.101

| Tag | Release | Status |
|---|---|---|
| `v5.65.101` | SWOCTS Cyber Range Release 5.65.101 | RangeBox image build fix: install `python-snap7` from PyPI after Kali dropped the `python3-snap7` apt package |

## Release 5.65.100

| Tag | Release | Status |
|---|---|---|
| `v5.65.100` | SWOCTS Cyber Range Release 5.65.100 | Ready-lab simulator bind-mount fix (`${LABS_HOST_PATH}` paths across 84 compose files), compose guard rejects relative/unsafe binds, Playwright end-to-end verification of the new labs |

## Release 5.65.99

| Tag | Release | Status |
|---|---|---|
| `v5.65.99` | SWOCTS Cyber Range Release 5.65.99 | Small security hardening: HTML-profile DOMPurify configuration for markdown, declared-target lab isolation audit matching, BOM-safe SQL-safety linting with documented `sql-safe` annotations |

## Release 5.65.98

| Tag | Release | Status |
|---|---|---|
| `v5.65.98` | SWOCTS Cyber Range Release 5.65.98 | Reliability and security hardening: fixes the platform-watchdog lock descriptor bug so health recovery runs, scopes data-integrity reviews to their recorded write window so new unattributed writes reopen the review and health warning, hardens unknown-role checks, and records dependency/security-audit notes |

## Release 5.65.97

| Tag | Release | Status |
|---|---|---|
| `v5.65.97` | SWOCTS Cyber Range Release 5.65.97 | Target-hinted lab session extension (caller-owned sessions only), deduplicated role checks, cryptography bill of materials (CBOM) with crypto inventory and simulator SBOM, refreshed third-party licences/notices, and documentation count alignment |

## Release 5.65.96

| Tag | Release | Status |
|---|---|---|
| `v5.65.96` | SWOCTS Cyber Range Release 5.65.96 | Recovery-code-used security notifications, dependency refresh (FastAPI 0.170, Uvicorn 0.58, SQLAlchemy 2.1.10, psycopg 3.3.11, and frontend lockfile updates), FastAPI 0.170 route-audit compatibility, regenerated About/SBOMs, docs toolchain alignment, and refreshed wiki CSP hashes |

## Release 5.65.95

| Tag | Release | Status |
|---|---|---|
| `v5.65.95` | SWOCTS Cyber Range Release 5.65.95 | Integrates the 82-lab December 2026 ready-lab pack, fixes standalone RangeBox launch, resolves accessibility and mobile affordance findings, declutters Career GPS, and adds dismissible onboarding highlights and notification preferences |

## Release 5.65.94

| Tag | Release | Status |
|---|---|---|
| `v5.65.94` | SWOCTS Cyber Range Release 5.65.94 | Additive instructor cohort overview, expanded quizzes and certification practice, polished ready-lab content pack, and hardened in-place deploys that force-recreate and verify the rebuilt frontend image |

## Release 5.65.93

| Tag | Release | Status |
|---|---|---|
| `v5.65.93` | SWOCTS Cyber Range Release 5.65.93 | Ready-labs CTF content pack for 82 labs across eight batches, 15 recognition entries, two certification practice pathways, and reconciled question-bank counts |

## Release 5.65.92

| Tag | Release | Status |
|---|---|---|
| `v5.65.92` | SWOCTS Cyber Range Release 5.65.92 | Restarts already-active host timers after unit installation and makes the database-integrity state and evidence readable to the deploy-user host check |

## Release 5.65.91

| Tag | Release | Status |
|---|---|---|
| `v5.65.91` | SWOCTS Cyber Range Release 5.65.91 | Actionable API error guidance and empty states, single-primary-action cleanup in TrackDetail/InstructorPanel, Peer Manager unprivileged unit configuration, RB-05 register closure, live-harness evidence for two labs, documentation reconciliation, and the post-install lab-image check fix |

## Release 5.65.90

| Tag | Release | Status |
|---|---|---|
| `v5.65.90` | SWOCTS Cyber Range Release 5.65.90 | Theme-token consistency in RangeBox, a `ready` RangeBox connect shortcut and debounced resize scaling, a Suspense route loading fallback, a Python-based post-install health probe, and corrected published lab counts; adds signed-tag GitHub Release publishing |

## Release 5.65.89

| Tag | Release | Status |
|---|---|---|
| `v5.65.89` | SWOCTS Cyber Range Release 5.65.89 | Fixes cold-boot host-unit recovery after the 24 December power outage: calendar watchdog and monitor timers, no Docker ordering on the watchdog, monitor checks after the platform starts, and Peer Manager waits for Docker |

## Release 5.65.88

| Tag | Release | Status |
|---|---|---|
| `v5.65.88` | SWOCTS Cyber Range Release 5.65.88 | Adds six ARTEX-reference labs, completes evidence-notebook opt-in/opt-out coverage for all 230 labs, and builds out Career GPS v1.2 with evidence tiers, freshness bands, and the opt-in 3D constellation plus Cyber DNA evidence depth |

## Release 5.65.87

| Tag | Release | Status |
|---|---|---|
| `v5.65.87` | SWOCTS Cyber Range Release 5.65.87 | Refreshes the Career GPS and admin modal manual screenshots and completes the admin navigation/Platform settings manual consistency sweep |

## Release 5.65.86

| Tag | Release | Status |
|---|---|---|
| `v5.65.86` | SWOCTS Cyber Range Release 5.65.86 | Fixes admin modal directive bindings, adds targeted screenshot capture support, and refreshes the Career GPS figures |

## Release 5.65.85

| Tag | Release | Status |
|---|---|---|
| `v5.65.85` | SWOCTS Cyber Range Release 5.65.85 | Shared confirmation and prompt dialogs replace all remaining native confirm/prompt calls, completing the frontend P0 review items |

## Release 5.65.84

| Tag | Release | Status |
|---|---|---|
| `v5.65.84` | SWOCTS Cyber Range Release 5.65.84 | Focus-trapped, focus-restoring accessible dialogs and native keyboard controls for instructor actions |

## Release 5.65.83

| Tag | Release | Status |
|---|---|---|
| `v5.65.83` | SWOCTS Cyber Range Release 5.65.83 | Frontend P0 privacy, navigation, copy, and accessibility fixes plus course-staff-only scoreboard and achievements listing |

## Release 5.65.82

| Tag | Release | Status |
|---|---|---|
| `v5.65.82` | SWOCTS Cyber Range Release 5.65.82 | Moves blocking RangeBox/upload work off the event loop, adds public endpoint rate limits, removes the WebSocket JWT fallback, and shortens the default access token to 1 hour |

## Release 5.65.81

| Tag | Release | Status |
|---|---|---|
| `v5.65.81` | SWOCTS Cyber Range Release 5.65.81 | Converts database-only route handlers to sync FastAPI handlers so they run in the threadpool |

## Release 5.65.80

| Tag | Release | Status |
|---|---|---|
| `v5.65.80` | SWOCTS Cyber Range Release 5.65.80 | Moves Argon2 password hashing and verification off the event loop for authentication and account-management routes |

## Release 5.65.79

| Tag | Release | Status |
|---|---|---|
| `v5.65.79` | SWOCTS Cyber Range Release 5.65.79 | Adds the generated route-protection gate and consolidates legacy startup schema changes into Alembic (`0083_inline_schema_parity`) |

## Release 5.65.78

| Tag | Release | Status |
|---|---|---|
| `v5.65.78` | SWOCTS Cyber Range Release 5.65.78 | Refreshes the user and admin manual and screenshots, cleans up active documentation, updates `.onboarding-docs`, and records the Student Lab Workspace MVP, all-pages review, and documentation backlog |

## Release 5.65.77

| Tag | Release | Status |
|---|---|---|
| `v5.65.77` | SWOCTS Cyber Range Release 5.65.77 | Adds a Space/NTN track knowledge check for `ntn-1-1`, corrects certification and quiz-bank counts in documentation, and refreshes Beginning Cybersecurity achievement wording |

## Release 5.65.76

| Tag | Release | Status |
|---|---|---|
| `v5.65.76` | SWOCTS Cyber Range Release 5.65.76 | Fixes the admin provisional NICE review queue (opens draft/unlisted labs, hides Mark reviewed on unmapped labs), makes Disk Management reachable from System and shows host disk usage, prunes older rollback tags safely, and adds bounded container log rotation (10 MB x 3) |

## Release 5.65.75

| Tag | Release | Status |
|---|---|---|
| `v5.65.75` | SWOCTS Cyber Range Release 5.65.75 | Returns a bodyless 204 from external-credential delete (fixes the ASGI "Response content longer than Content-Length" log error), plus the frontend credential/atlas tests and workbook free-training link corrections |

## Release 5.65.74

| Tag | Release | Status |
|---|---|---|
| `v5.65.74` | SWOCTS Cyber Range Release 5.65.74 | Accessibility follow-up to 5.65.72/5.65.73: removes the profile menu link's redundant aria-label so the UI smoke `label-content-name-mismatch` is clear |

## Release 5.65.73

| Tag | Release | Status |
|---|---|---|
| `v5.65.73` | SWOCTS Cyber Range Release 5.65.73 | Lint-gate follow-up to 5.65.72: exports `ExternalCredential` through the models package `__all__` so the backend ruff gate is green |

## Release 5.65.72

| Tag | Release | Status |
|---|---|---|
| `v5.65.72` | SWOCTS Cyber Range Release 5.65.72 | External learning opportunities and self-reported credentials mapped into the Career Atlas and Career GPS; fixes production SSO split-horizon host routing, UI smoke expectations and accessibility findings, dead OT guide links, and the NTN release-proof flag check |

## Release 5.65.71

| Tag | Release | Status |
|---|---|---|
| `v5.65.71` | SWOCTS Cyber Range Release 5.65.71 | Unifies fictional organisations in learner-facing workbooks, labs, generated data, and fixtures under the Trailline name; refreshes deterministic sample hashes and release integrity evidence |

## Release 5.65.70

| Tag | Release | Status |
|---|---|---|
| `v5.65.70` | SWOCTS Cyber Range Release 5.65.70 | Saves only changed editable platform settings so the guest allowlist saves; adds event-aware rate limits to passkey login and removes account/credential disclosure from `/login/begin` |

## Release 5.65.69

| Tag | Release | Status |
|---|---|---|
| `v5.65.69` | SWOCTS Cyber Range Release 5.65.69 | Career GPS 2D charts: position map, route chart, and transfer chart on the navigation contract |

## Release 5.65.68

| Tag | Release | Status |
|---|---|---|
| `v5.65.68` | SWOCTS Cyber Range Release 5.65.68 | Seeds the NTN track (and OT level 3) so lab discovery imports `ntn-1-1-bus-telemetry-and-commands`; adds a searchable checkbox picker for the guest lab allowlist |

## Release 5.65.67

| Tag | Release | Status |
|---|---|---|
| `v5.65.67` | SWOCTS Cyber Range Release 5.65.67 | Evidence notebook soft-gate rollout expanded from 3 pilot labs to 44 labs whose existing assessment criteria require non-flag work, plus a rollout rubric gate |

## Release 5.65.66

| Tag | Release | Status |
|---|---|---|
| `v5.65.66` | SWOCTS Cyber Range Release 5.65.66 | Fail-closed guest access settings, course-load error surfacing and prebuild dismissal persistence, plus Forgejo/Authentik/Artifact Keeper onboarding and deployment documentation |

## Release 5.65.65

| Tag | Release | Status |
|---|---|---|
| `v5.65.65` | SWOCTS Cyber Range Release 5.65.65 | Evidence notebook pilot (soft gate) on BEG02 Logs and Event Review, BEG03 Log Detective, and SWSEC02 Negative Tests and Evidence |

## Release 5.65.64

| Tag | Release | Status |
|---|---|---|
| `v5.65.64` | SWOCTS Cyber Range Release 5.65.64 | Adds the Space Systems (NTN) competency domain; `ntn-1-1` is mapped to NTN competencies instead of borrowing OT-009 |

## Release 5.65.63

| Tag | Release | Status |
|---|---|---|
| `v5.65.63` | SWOCTS Cyber Range Release 5.65.63 | AI02 policy and negative tests, SWSEC01 remediation and regression split, BEG02 target authority model |

## Release 5.65.62

| Tag | Release | Status |
|---|---|---|
| `v5.65.62` | SWOCTS Cyber Range Release 5.65.62 | Curriculum corrections for BEG03, AI01, AI02, OT01, OT02 and SWSEC02 |

## Release 5.65.61

| Tag | Release | Status |
|---|---|---|
| `v5.65.61` | SWOCTS Cyber Range Release 5.65.61 | Metasploit track introduction matches the target's KVM fallback; L1.3 states what counts as validation; L1.1–L1.3 share one evidence record |

## Release 5.65.60

| Tag | Release | Status |
|---|---|---|
| `v5.65.60` | SWOCTS Cyber Range Release 5.65.60 | `deploy-updates.sh` detects the in-place `platform/` layout and hands over to `deploy-inplace.sh`, dropping root under sudo |

The production host runs the in-place layout, so the older command failed at
preflight with `docker-compose.yml not found`. It now recognises the layout and
executes `scripts/deploy-inplace.sh` with the same `--dry-run`, `--force`,
`--canary` and `DEPLOY_TAG` intent. Under sudo it drops to `$SUDO_USER`, because
the in-place updater runs as the checkout owner so the build and checkout do not
leave root-owned files behind. `--list-backups` still lists `.backups/` on both
layouts.

## Release 5.65.59

| Tag | Release | Status |
|---|---|---|
| `v5.65.59` | SWOCTS Cyber Range Release 5.65.59 | Fixes the prebuild lock opened in 5.65.58, which closed its descriptor before `flock` and made every background lab-image refresh exit immediately |

`5.65.58` probed the lock file in a subshell, so on success the main shell had no
descriptor 9 and `flock -n 9` failed with `Bad file descriptor`, which the script
read as "another prebuild is running". The chosen file is now opened in the main
shell, and a lock failure other than contention exits with an explanation instead
of a silent skip.

## Release 5.65.58

| Tag | Release | Status |
|---|---|---|
| `v5.65.58` | SWOCTS Cyber Range Release 5.65.58 | Disk Management reports real sizes, the image prune keeps lab and rollback images, and the lab prebuild lock no longer fails on a root-owned file |

Fixes found while clearing production from 8.6 GB free to 49 GB:

- `GET /admin/docker/disk-usage` summed each image's `Size`, counting shared layers once per image, so production reported 408 GB of images on a 195 GB disk. Uses the daemon's `LayersSize` and caps reclaimable at it.
- `POST /admin/docker/prune-images` removed every unused image, including all 224 prebuilt lab images and every `pre-*` rollback tag. Now removes only dangling images and superseded digest tags where `:latest` still exists, keeps `pre-*` and in-use images, and requires `confirm=true`.
- `scripts/prebuild-labs.sh` opened `/tmp/ocr-lab-prebuild.lock` directly, so a manual run after a root-run deploy died with `Permission denied`. Falls back to a per-user lock.

## Release 5.65.57

| Tag | Release | Status |
|---|---|---|
| `v5.65.57` | SWOCTS Cyber Range Release 5.65.57 | Curriculum corrections across NET00, WIN01, BEG01–03 and OSINT01; three RangeBox/session fixes; the space lab mapped to competencies that describe it |

Corrects claims the external curriculum review raised and each one was checked
against the repository first: the WIN01 enumeration target is Ubuntu with Samba,
xrdp and OpenLDAP rather than a Windows domain controller, and its 1.2 target now
exposes 8081 so the full-range scan finds something; the OSINT01 evidence image
carries Windsor coordinates instead of 0,0; BEG01/BEG02 gain safe archive
inspection, parse-before-decode URL analysis, `mkdir -p` semantics, the email
`Received` trust boundary, `curl -w` for the client address, fail-closed log
downloads, and separated socket states.

Frontend: a transient `/api/setup/status` failure no longer suppresses the setup
redirect for the session; the standalone queue poll stops when the entry is gone;
the capacity retry reports a dead end; the standalone viewer no longer offers an
extend action that cannot work.

`5.65.56` was prepared and documented but never tagged; its content ships inside
this release.

## Release 5.65.56

| Tag | Release | Status |
|---|---|---|
| `v5.65.56` | SWOCTS Cyber Range Release 5.65.56 | First non-terrestrial lab (`ntn-1-1-bus-telemetry-and-commands`), the `space` category across schema, metadata, NICE and Skill DNA, and the chapter workbook |

Prepared 14 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.56-DELIVERABLES.md`.

## Release 5.65.55

| Tag | Release | Status |
|---|---|---|
| `v5.65.55` | SWOCTS Cyber Range Release 5.65.55 | The RangeBox launch queue: FIFO with reservations and a bound, three endpoints, and a page that shows the learner their place and launches them when admitted |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.55-DELIVERABLES.md`.

## Release 5.65.54

| Tag | Release | Status |
|---|---|---|
| `v5.65.54` | SWOCTS Cyber Range Release 5.65.54 | RangeBox capacity is a bounded hold: the launch re-checks for up to 20 s, then refuses with `Retry-After` and usage, and the page counts down instead of saying "Unavailable" |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.54-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.54`.

## Release 5.65.53

| Tag | Release | Status |
|---|---|---|
| `v5.65.53` | SWOCTS Cyber Range Release 5.65.53 | Completes the user-details modal: `.modal.modal--xlarge` width. First release shipping the modal to production; 5.65.49 through 5.65.52 are development-only |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.53-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.53`.

## Release 5.65.52

| Tag | Release | Status |
|---|---|---|
| `v5.65.52` | SWOCTS Cyber Range Release 5.65.52 | Completes the user-details modal: the element rules (`.user-*__*`, badges, stat cards, grid) were missing from the style lift. First release that ships the modal to production |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.52-DELIVERABLES.md`.

## Release 5.65.51

| Tag | Release | Status |
|---|---|---|
| `v5.65.51` | SWOCTS Cyber Range Release 5.65.51 | **Development-only.** Fixes the self-closing dialog binding; superseded by 5.65.52, which completes the modal's styles |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.51-DELIVERABLES.md`.

## Release 5.65.50

| Tag | Release | Status |
|---|---|---|
| `v5.65.50` | SWOCTS Cyber Range Release 5.65.50 | **Development-only.** Restores the user-details dialog's base rules; superseded by 5.65.51, which fixes the self-closing directive binding |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.50-DELIVERABLES.md`.

## Release 5.65.49

| Tag | Release | Status |
|---|---|---|
| `v5.65.49` | SWOCTS Cyber Range Release 5.65.49 | **Development-only.** Users split finishes: the user-details modal extracted; superseded by 5.65.50, which restores the dialog's overlay, size, and fade styles |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.49-DELIVERABLES.md`.

## Release 5.65.48

| Tag | Release | Status |
|---|---|---|
| `v5.65.48` | SWOCTS Cyber Range Release 5.65.48 | Seventh `system` tab slice: the shell extracted to `AdminSystemTab.vue` with the sub-tab in `useSystemTab()`, plus the admin capture path (`admin-enroll.mjs`, `admin-capture.mjs`) that makes before/after verification possible |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.48-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.48`. The admin capture identity exists on development only.

## Release 5.65.47

| Tag | Release | Status |
|---|---|---|
| `v5.65.47` | SWOCTS Cyber Range Release 5.65.47 | Sixth `system` tab slice: the exercise tester extracted around `useExerciseTester()`, because the Exercises tab's quick-test row shows the same run |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.47-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.47`.

## Release 5.65.46

| Tag | Release | Status |
|---|---|---|
| `v5.65.46` | SWOCTS Cyber Range Release 5.65.46 | Fifth `system` tab slice: stress tester extracted to `AdminSystemStressPanel.vue`, with the event poll reattaching on mount and cleared on unmount |

Prepared 13 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.46-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.46`.

## Release 5.65.45

| Tag | Release | Status |
|---|---|---|
| `v5.65.45` | SWOCTS Cyber Range Release 5.65.45 | Fourth `system` tab slice: backups extracted to `AdminSystemBackupsPanel.vue`, and the software-integrity panel's missing `v-if` (shipped in 5.65.41) restored |

Prepared 12 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.45-DELIVERABLES.md`.

Deployed to development and production on 13 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.45`.

## Release 5.65.44

| Tag | Release | Status |
|---|---|---|
| `v5.65.44` | SWOCTS Cyber Range Release 5.65.44 | Third `system` tab slice: health and metrics extracted to `AdminSystemHealthPanel.vue` and `AdminSystemMetricsPanel.vue`, with the release check shared through `useReleaseCheck()` |

Prepared 12 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.44-DELIVERABLES.md`.

Deployed to development and production on 12 December 2026. No database
migration; Alembic remains `0081_webauthn`. Production rollback images are
`pre-v5.65.44`.

## Release 5.65.43

| Tag | Release | Status |
|---|---|---|
| `v5.65.43` | SWOCTS Cyber Range Release 5.65.43 | Second `system` tab slice: data integrity extracted to `AdminSystemIntegrityPanel.vue` with its own state, review forms, and fetch |

Prepared 12 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.43-DELIVERABLES.md`.

## Release 5.65.42

| Tag | Release | Status |
|---|---|---|
| `v5.65.42` | SWOCTS Cyber Range Release 5.65.42 | UI smoke fails on rejected credentials instead of reporting a skip as success; software-integrity banner spacing fixed |

Prepared 11 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.42-DELIVERABLES.md`.

## Release 5.65.41

| Tag | Release | Status |
|---|---|---|
| `v5.65.41` | SWOCTS Cyber Range Release 5.65.41 | First `system` tab slice: software integrity extracted to `AdminSystemSoftwarePanel.vue` with its own state and fetch |

Prepared 11 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.41-DELIVERABLES.md`.

## Release 5.65.40

| Tag | Release | Status |
|---|---|---|
| `v5.65.40` | SWOCTS Cyber Range Release 5.65.40 | Tenancy decision recorded as ADR 0016, CI now verifies the OpenAPI export and generates types from it, and Dependabot is reduced to security-only |

Prepared 11 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.40-DELIVERABLES.md`.

## Release 5.65.39

| Tag | Release | Status |
|---|---|---|
| `v5.65.39` | SWOCTS Cyber Range Release 5.65.39 | Threat register gains owners, review dates, and expiring acceptances; health view gains four control-effectiveness signals (failed MFA rate, revocation latency, wiki auth subrequests, pool saturation) |

Prepared 11 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.39-DELIVERABLES.md`.

## Release 5.65.38

| Tag | Release | Status |
|---|---|---|
| `v5.65.38` | SWOCTS Cyber Range Release 5.65.38 | Load baseline published, saturated pool now answers 503 with Retry-After, and the pool checkout timeout drops from 30 s to a configurable 5 s |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.38-DELIVERABLES.md` and
`docs/LOAD-TEST-BASELINE.md`.

## Release 5.65.37

| Tag | Release | Status |
|---|---|---|
| `v5.65.37` | SWOCTS Cyber Range Release 5.65.37 | Edit-user modal extracted to `AdminUserEditModal.vue`, shared display/error/password helpers moved to utils, and the users tab's dead styles removed |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.37-DELIVERABLES.md`.

## Release 5.65.36

| Tag | Release | Status |
|---|---|---|
| `v5.65.36` | SWOCTS Cyber Range Release 5.65.36 | Account deletion uses `ConfirmDialog` with a typed-username gate instead of `window.prompt` |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.36-DELIVERABLES.md`.

## Release 5.65.35

| Tag | Release | Status |
|---|---|---|
| `v5.65.35` | SWOCTS Cyber Range Release 5.65.35 | Admin users table extracted into `AdminUserTable.vue` (search, filters, table, pagination), with view state kept in the session and the search field spanning its column |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.35-DELIVERABLES.md`.

## Release 5.65.34

| Tag | Release | Status |
|---|---|---|
| `v5.65.34` | SWOCTS Cyber Range Release 5.65.34 | Development deploy builds the wiki-builder image before running it, so a builder change cannot ship as a silent no-op |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.34-DELIVERABLES.md`.

## Release 5.65.33

| Tag | Release | Status |
|---|---|---|
| `v5.65.33` | SWOCTS Cyber Range Release 5.65.33 | Workbook figures load lazily below the fold (the chapter's lead figure stays eager), applied by the wiki builder at publish time |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.33-DELIVERABLES.md`.

## Release 5.65.32

| Tag | Release | Status |
|---|---|---|
| `v5.65.32` | SWOCTS Cyber Range Release 5.65.32 | Route prefetch on pointer or focus intent: a lazily imported view's chunk starts downloading before the click, once per route, and stays quiet on metered connections |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.32-DELIVERABLES.md`.

## Release 5.65.31

| Tag | Release | Status |
|---|---|---|
| `v5.65.31` | SWOCTS Cyber Range Release 5.65.31 | Edge load and abuse: cache the per-asset wiki auth subrequest keyed by session cookie, and rate-limit `/api/auth/login` at the edge above the backend allowance |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.31-DELIVERABLES.md`.

## Release 5.65.30

| Tag | Release | Status |
|---|---|---|
| `v5.65.30` | SWOCTS Cyber Range Release 5.65.30 | Recovery codes in Profile → Security: generate, one-time display, download, and a required acknowledgement |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.30-DELIVERABLES.md`.

## Release 5.65.29

| Tag | Release | Status |
|---|---|---|
| `v5.65.29` | SWOCTS Cyber Range Release 5.65.29 | Identity revalidation: open tabs refresh the account every five minutes and on return, so roles and the impersonation banner stay truthful |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.29-DELIVERABLES.md`.

## Release 5.65.28

| Tag | Release | Status |
|---|---|---|
| `v5.65.28` | SWOCTS Cyber Range Release 5.65.28 | Admin users split, first slice: the Import/Export panel is its own async component, and import confirmation uses ConfirmDialog |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.28-DELIVERABLES.md`.

## Release 5.65.27

| Tag | Release | Status |
|---|---|---|
| `v5.65.27` | SWOCTS Cyber Range Release 5.65.27 | Admin: the Needs attention landing with the legacy stats strip hidden on it (`5.65.26` was development-only) |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.27-DELIVERABLES.md`.

## Release 5.65.26

| Tag | Release | Status |
|---|---|---|
| `v5.65.26` | SWOCTS Cyber Range Release 5.65.26 | **Development-only.** The Needs attention landing; the legacy stats strip still showed, fixed in 5.65.27 |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.26-DELIVERABLES.md`.

## Release 5.65.25

| Tag | Release | Status |
|---|---|---|
| `v5.65.25` | SWOCTS Cyber Range Release 5.65.25 | Reliability: a global error boundary and uncaught-error handler, with reload and dashboard recovery |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.25-DELIVERABLES.md`.

## Release 5.65.24

| Tag | Release | Status |
|---|---|---|
| `v5.65.24` | SWOCTS Cyber Range Release 5.65.24 | Multi-tab authentication: one refresh leader across tabs, token adoption instead of concurrent rotation, and no silent impersonation in a new tab |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.24-DELIVERABLES.md`.

## Release 5.65.23

| Tag | Release | Status |
|---|---|---|
| `v5.65.23` | SWOCTS Cyber Range Release 5.65.23 | Navigation: a shorter default sidebar with a More toggle, and a role-aware Ctrl+K command palette |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.23-DELIVERABLES.md`.

## Release 5.65.22

| Tag | Release | Status |
|---|---|---|
| `v5.65.22` | SWOCTS Cyber Range Release 5.65.22 | RangeBox polish: a connecting overlay for Kasm, a reload action, reconnect on tab return, a remembered mobile bypass, and a safer lab dock |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.22-DELIVERABLES.md`.

## Release 5.65.21

| Tag | Release | Status |
|---|---|---|
| `v5.65.21` | SWOCTS Cyber Range Release 5.65.21 | Learner experience: the student dashboard's analytics, surveys, and completion matrix are collapsed, and the sidebar accessible name matches its visible text |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.21-DELIVERABLES.md`.

## Release 5.65.20

| Tag | Release | Status |
|---|---|---|
| `v5.65.20` | SWOCTS Cyber Range Release 5.65.20 | UI patch: visible keyboard focus, keyboard-operable headers, a queued toast channel, and a distinct RangeBox session-ended state with extension |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.20-DELIVERABLES.md`.

## Release 5.65.19

| Tag | Release | Status |
|---|---|---|
| `v5.65.19` | SWOCTS Cyber Range Release 5.65.19 | Security patch: mandatory MFA enrollment for local admin and instructor sessions, plus opt-in passkey sign-in |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.19-DELIVERABLES.md`.

## Release 5.65.18

| Tag | Release | Status |
|---|---|---|
| `v5.65.18` | SWOCTS Cyber Range Release 5.65.18 | Ops patch: an explicit offsite ssh identity for the monitor, and supply-chain coverage for the root-run monitor and its units |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.18-DELIVERABLES.md`.

## Release 5.65.17

| Tag | Release | Status |
|---|---|---|
| `v5.65.17` | SWOCTS Cyber Range Release 5.65.17 | The Cyber GPS to Career GPS rename across the UI, documents, workbook, and manual; the stored identifier stays `cyber_gps` |

Prepared 10 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.17-DELIVERABLES.md`.

## Release 5.65.16

| Tag | Release | Status |
|---|---|---|
| `v5.65.16` | SWOCTS Cyber Range Release 5.65.16 | Career GPS navigation contract (position, routes, pivot), and the Release 6 chart scope |

Prepared 8 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.16-DELIVERABLES.md`.

## Release 5.65.15

| Tag | Release | Status |
|---|---|---|
| `v5.65.15` | SWOCTS Cyber Range Release 5.65.15 | Dependency majors, memory ceilings for the legacy install, and the external learning-resource register |

Prepared 8 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.15-DELIVERABLES.md`.

## Release 5.65.14

| Tag | Release | Status |
|---|---|---|
| `v5.65.14` | SWOCTS Cyber Range Release 5.65.14 | Dependency advisories cleared, in-range currency pass, restore drill fixed for append-only tables |

Prepared 8 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.14-DELIVERABLES.md`.

## Release 5.65.13

| Tag | Release | Status |
|---|---|---|
| `v5.65.13` | SWOCTS Cyber Range Release 5.65.13 | Upload sanitisation and limits, SAML/LDAP email linking opt-in, link-local IdP fetch guard, deploy safety net, container memory ceilings, journey-ticket tenancy |

Prepared 7 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.13-DELIVERABLES.md`.

## Release 5.65.12

| Tag | Release | Status |
|---|---|---|
| `v5.65.12` | SWOCTS Cyber Range Release 5.65.12 | Lab compose allowlist, SSO link hardening, egress cleanup, KasmVNC 6080 restriction, Web lab content pass |

Prepared 6 December 2026. See `docs/archive/release-deliverables/RELEASE-5.65.12-DELIVERABLES.md`.

## Release 5.65.11

| Tag | Release | Status |
|---|---|---|
| `v5.65.11` | SWOCTS Cyber Range Release 5.65.11 | Instance identity rejects a container-ID host name |

Deployed to production and development on 6 December 2026. Supersedes `v5.65.10`
for the identity guard only.

## Release 5.65.10

| Tag | Release | Status |
|---|---|---|
| `v5.65.10` | SWOCTS Cyber Range Release 5.65.10 | Boot watchdog, failover identity in the admin UI, instance-aware monitoring, and the Authentik access gate |

Deliverables: [Release 5.65.10 deliverables](archive/release-deliverables/RELEASE-5.65.10-DELIVERABLES.md).

Deployed to production and development on 6 December 2026. The boot units still
need one `sudo` install on each host.

## Release 5.65.9

| Tag | Release | Status |
|---|---|---|
| `v5.65.9` | SWOCTS Cyber Range Release 5.65.9 | Signed annotated tag: the About PostgreSQL health row reconciles with the live 17 line |

## Release 5.65.8

| Tag | Release | Status |
|---|---|---|
| `v5.65.8` | SWOCTS Cyber Range Release 5.65.8 | Signed annotated tag: RangeBox Firefox profile seed, the deploy guard fix, and the critical-infrastructure catalogue map |

Deliverables: [Release 5.65.7 deliverables](archive/release-deliverables/RELEASE-5.65.7-DELIVERABLES.md) plus
[Release 5.65.8 deliverables](archive/release-deliverables/RELEASE-5.65.8-DELIVERABLES.md).

Deployed to production on 5 December 2026; the wiki build sanitized 389 Markdown
sources, and both RangeBox images were rebuilt on the host.

Supersedes `v5.65.7`, which was tagged but never deployed because production had
stale lab networks. The deploy guard now counts lab networks that still have a
running container, so an error session cannot block a maintenance window again.

## Release 5.65.7

| Tag | Release | Status |
|---|---|---|
| `v5.65.7` | SWOCTS Cyber Range Release 5.65.7 | Signed annotated tag: workbook Markdown sanitisation before the wiki build, frontend hardening from the audit, and the pilot and learner documentation |

Deliverables: [Release 5.65.7 deliverables](archive/release-deliverables/RELEASE-5.65.7-DELIVERABLES.md).

Tagged 5 December 2026. Not deployed: the production release guard refused on
active lab networks, and the sanitizer needs the wiki-builder image rebuilt on
the host. Superseded by `v5.65.8`.

## Release 5.65.6

| Tag | Release | Status |
|---|---|---|
| `v5.65.6` | SWOCTS Cyber Range Release 5.65.6 | Signed annotated tag: RangeBox clear wrapper and one-time banner, PostgreSQL 17 upgrade, and the frontend audit fixes |

Deployed to production on 5 December 2026 after a full restore into PostgreSQL
17.12 (146 completions, 73 users, 223 labs). Rollback images `pre-v5.65.6`.
Superseded by `v5.65.8`.

## Release 5.65.4

| Tag | Release | Status |
|---|---|---|
| `v5.65.4` | SWOCTS Cyber Range Release 5.65.4 | Signed annotated tag: PostgreSQL 17, event card extraction, doctor script, and the release-process fixes from the December debt review |

Deliverables: [Release 5.65.4 deliverables](archive/release-deliverables/RELEASE-5.65.4-DELIVERABLES.md).

Deployed to production on 5 December 2026; development remains on 5.65.3 with
PostgreSQL 15 until it moves to the platform layout. No schema migration;
Alembic remains `0080_beginning_level_names`.

## Release 5.65.3

| Tag | Release | Status |
|---|---|---|
| `v5.65.3` | SWOCTS Cyber Range Release 5.65.3 | Signed annotated tag: events highlight and past-event archive, trilingual glossary and OQLF import, unmeasured-export fix, and a password-generation retry |

Deliverables: [Release 5.65.3 deliverables](archive/release-deliverables/RELEASE-5.65.3-DELIVERABLES.md).

Deployed to development and production on 5 December 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.65.2

| Tag | Release | Status |
|---|---|---|
| `v5.65.2` | SWOCTS Cyber Range Release 5.65.2 | **Superseded before deployment.** Tagged and signed, then outrun by the export fix; its content shipped in 5.65.3 |

Not deployed to any host. No migration.

## Release 5.65.1

| Tag | Release | Status |
|---|---|---|
| `v5.65.1` | SWOCTS Cyber Range Release 5.65.1 | Signed annotated tag: documentation-only patch — regenerated curriculum inventory, consolidated review, ICTC taxonomy, CyberTitan proposal, responsible AI module and exercise, i18n plan and glossary |

Deliverables: [Release 5.65.1 deliverables](archive/release-deliverables/RELEASE-5.65.1-DELIVERABLES.md).

Deployed to development and production on 5 December 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.65.0

| Tag | Release | Status |
|---|---|---|
| `v5.65.0` | SWOCTS Cyber Range Release 5.65.0 | Signed annotated tag: replaces the operator user-management script with the application's own hashing, policy, session revocation, and audit. |

Deliverables: [Release 5.65.0 deliverables](archive/release-deliverables/RELEASE-5.65.0-DELIVERABLES.md).

Deployed to development and production on 3 December 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.64.1

| Tag | Release | Status |
|---|---|---|
| `v5.64.1` | SWOCTS Cyber Range Release 5.64.1 | Signed annotated tag: restores the first-run onboarding label and brings the learner dashboard back inside the i18n string budget. |

Deliverables: [Release 5.64.1 deliverables](archive/release-deliverables/RELEASE-5.64.1-DELIVERABLES.md).

Deployed to development and production on 3 December 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.64.0

| Tag | Release | Status |
|---|---|---|
| `v5.64.0` | SWOCTS Cyber Range Release 5.64.0 | Signed annotated tag: closes the disaster-recovery trust-chain bypass, hashes the backend and frontend source shipped to production, and puts one next action at the top of the learner home page. |

Deliverables: [Release 5.64.0 deliverables](archive/release-deliverables/RELEASE-5.64.0-DELIVERABLES.md).

Deployed to development and production on 3 December 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.63.14

| Tag | Release | Status |
|---|---|---|
| `v5.63.14` | SWOCTS Cyber Range Release 5.63.14 | Signed annotated tag: recover a tab left open across a deploy so lazy-route chunks from the previous build cannot turn every button into a 404. |

Deliverables: [Release 5.63.14 deliverables](archive/release-deliverables/RELEASE-5.63.14-DELIVERABLES.md).

Deployed to development and production on 30 November 2026. No database
migration; Alembic remains `0080_beginning_level_names`.

## Release 5.62.0

| Tag | Release | Status |
|---|---|---|
| `v5.62.0` | SWOCTS Cyber Range Release 5.62.0 | Signed annotated tag: the 6.5 evidence/consent/retention/research milestone and the 7.1 journey contract. |

Deliverables: [Release 5.62.0 deliverables](archive/release-deliverables/RELEASE-5.62.0-DELIVERABLES.md).

## Release 5.61.5

| Tag | Release | Status |
|---|---|---|
| `v5.61.5` | SWOCTS Cyber Range Release 5.61.5 | Signed annotated tag: exam mode, ATT&CK validation, notebook guidance, the submit fix, and the curriculum revision gate. |

Deliverables: [Release 5.61.5 deliverables](archive/release-deliverables/RELEASE-5.61.5-DELIVERABLES.md).

## Release 5.61.4

| Tag | Release | Status |
|---|---|---|
| `v5.61.4` | SWOCTS Cyber Range Release 5.61.4 | Signed annotated tag: SWOCTS wallpaper in the Kali RangeBox, with a fast image refresh overlay. |

Deliverables: [Release 5.61.4 deliverables](archive/release-deliverables/RELEASE-5.61.4-DELIVERABLES.md).

## Release 5.61.3

| Tag | Release | Status |
|---|---|---|
| `v5.61.3` | SWOCTS Cyber Range Release 5.61.3 | Signed annotated tag: the EICAR flag source and hint fix. |

Deliverables: [Release 5.61.3 deliverables](archive/release-deliverables/RELEASE-5.61.3-DELIVERABLES.md).

## Release 5.61.2

| Tag | Release | Status |
|---|---|---|
| `v5.61.2` | SWOCTS Cyber Range Release 5.61.2 | Signed annotated tag: the Kasm clipboard bridge, so learners can paste into and copy out of the desktop. |

Deliverables: [Release 5.61.2 deliverables](archive/release-deliverables/RELEASE-5.61.2-DELIVERABLES.md).

## Release 5.61.1

| Tag | Release | Status |
|---|---|---|
| `v5.61.1` | SWOCTS Cyber Range Release 5.61.1 | Signed annotated tag: the lab-launch flag fix, 223 imported contract reviews with the hash/RLS export fixes, the topology contract gate, and the hint/ATT&CK corrections. |

Deliverables: [Release 5.61.1 deliverables](archive/release-deliverables/RELEASE-5.61.1-DELIVERABLES.md).

## Release 5.61.0

| Tag | Release | Status |
|---|---|---|
| `v5.61.0` | SWOCTS Cyber Range Release 5.61.0 | Signed annotated tag: evidence notebook and instructor grading, the status-code trust lab, the lab-count gate, and host-script/backup/TLS/monitoring hardening. |

Deliverables: [Release 5.61.0 deliverables](archive/release-deliverables/RELEASE-5.61.0-DELIVERABLES.md).

## Release 5.60.0

| Tag | Release | Status |
|---|---|---|
| `v5.60.0` | SWOCTS Cyber Range Release 5.60.0 | Signed annotated tag: tester flag redaction and timeout hardening, analytics minor-exclusion fix, admin threadpool correction, host-script trust and secret-hygiene hardening, and an automated privacy audit gate. |

Deliverables: [Release 5.60.0 deliverables](archive/release-deliverables/RELEASE-5.60.0-DELIVERABLES.md).

## Release 5.59.0

| Tag | Release | Status |
|---|---|---|
| `v5.59.0` | SWOCTS Cyber Range Release 5.59.0 | Signed annotated tag: Capstone Builder editor and Markdown/PDF exports, per-session flags for 149 of 222 labs with replace mode, a runtime flag verifier, and the flag-exposure Quality gate. |

Deliverables: [Release 5.59.0 deliverables](archive/release-deliverables/RELEASE-5.59.0-DELIVERABLES.md).

## Release 5.58.1

| Tag | Release | Status |
|---|---|---|
| `v5.58.1` | SWOCTS Cyber Range Release 5.58.1 | Signed annotated tag: documentation-only patch — landing-page README, aligned current claims, historical labels, browse-by-intent docs index, and repaired punctuation. |

Deliverables: [Release 5.58.1 deliverables](archive/release-deliverables/RELEASE-5.58.1-DELIVERABLES.md).

## Release 5.58.0

| Tag | Release | Status |
|---|---|---|
| `v5.58.0` | SWOCTS Cyber Range Release 5.58.0 | Signed annotated tag: per-session flags for baked labs (112 of 222), LAB_FLAG for runtime labs, digest-pinned lab base images, and lab friction plus LMS gradebook reports. |

Deliverables: [Release 5.58.0 deliverables](archive/release-deliverables/RELEASE-5.58.0-DELIVERABLES.md).

## Release 5.57.0

| Tag | Release | Status |
|---|---|---|
| `v5.57.0` | SWOCTS Cyber Range Release 5.57.0 | Signed annotated tag: shared metadata across all 222 labs, lab quality gate, instructor friction report, copyable workspace context, and per-session flags for environment-driven labs. |

Deliverables: [Release 5.57.0 deliverables](archive/release-deliverables/RELEASE-5.57.0-DELIVERABLES.md).

## Release 5.56.4

| Tag | Release | Status |
|---|---|---|
| `v5.56.4` | SWOCTS Cyber Range Release 5.56.4 | Signed annotated tag: test, API manual, and i18n baseline alignment for the 5.56.3 security release. Runtime unchanged. |

Deliverables: [Release 5.56.4 deliverables](archive/release-deliverables/RELEASE-5.56.4-DELIVERABLES.md).

## Release 5.56.3

| Tag | Release | Status |
|---|---|---|
| `v5.56.3` | SWOCTS Cyber Range Release 5.56.3 | Signed annotated tag: analytics minor-exclusion, pseudonymous survey responses, RBAC course-staff scope and drift report, break-glass approval default, TOTP replay protection, and Argon2id recovery codes. |

Deliverables: [Release 5.56.3 deliverables](archive/release-deliverables/RELEASE-5.56.3-DELIVERABLES.md).

## Release 5.56.2

| Tag | Release | Status |
|---|---|---|
| `v5.56.2` | SWOCTS Cyber Range Release 5.56.2 | Signed annotated tag: Karate API-testing labs, documentation governance, developer onboarding, and the blackbox security suite. |

Deliverables: [Release 5.56.2 deliverables](archive/release-deliverables/RELEASE-5.56.2-DELIVERABLES.md).

## Release 5.56.1

| Tag | Release | Status |
|---|---|---|
| `v5.56.1` | SWOCTS Cyber Range Release 5.56.1 | Signed annotated tag: regenerated competency, lab-outcome, and NICE records for the 218-lab catalogue. |

Deliverables: [Release 5.56.1 deliverables](archive/release-deliverables/RELEASE-5.56.1-DELIVERABLES.md).

## Release 5.56.0

| Tag | Release | Status |
|---|---|---|
| `v5.56.0` | SWOCTS Cyber Range Release 5.56.0 | Signed annotated tag: the researcher self-audit OSINT lab, workbook remediation exercise, and generated tester/competency records. |

Deliverables: [Release 5.56.0 deliverables](archive/release-deliverables/RELEASE-5.56.0-DELIVERABLES.md).

## Release 5.55.2

| Tag | Release | Status |
|---|---|---|
| `v5.55.2` | SWOCTS Cyber Range Release 5.55.2 | Signed annotated tag: canonical pathway-to-track mapping so Penetration Tester and the other career pathways show every available core track. |

Deliverables: [Release 5.55.2 deliverables](archive/release-deliverables/RELEASE-5.55.2-DELIVERABLES.md).

## Release 5.55.1

| Tag | Release | Status |
|---|---|---|
| `v5.55.1` | SWOCTS Cyber Range Release 5.55.1 | Signed annotated tag: URL-backed exercise focus, server-side career-pathway narrowing, and least-privilege filtering after the existing visibility checks. |

Deliverables: [Release 5.55.1 deliverables](archive/release-deliverables/RELEASE-5.55.1-DELIVERABLES.md).

## Release 5.55.0

| Tag | Release | Status |
|---|---|---|
| `v5.55.0` | SWOCTS Cyber Range Release 5.55.0 | Signed annotated tag: career-focused exercise catalogue with a Cybersecurity Foundations default, a switchable career target, and a dashboard track list that follows the same focus. |

Deliverables: [Release 5.55.0 deliverables](archive/release-deliverables/RELEASE-5.55.0-DELIVERABLES.md).

## Release 5.54.2

| Tag | Release | Status |
|---|---|---|
| `v5.54.2` | SWOCTS Cyber Range Release 5.54.2 | Signed annotated tag: build the split-layout wiki with the shared one-shot `wiki-builder`, with no root `mkdocs.yml` dependency. |

Deliverables: [Release 5.54.2 deliverables](archive/release-deliverables/RELEASE-5.54.2-DELIVERABLES.md).

## Release 5.54.1

| Tag | Release | Status |
|---|---|---|
| `v5.54.1` | SWOCTS Cyber Range Release 5.54.1 | Signed annotated tag: keep the briefing pop-out workbook link reactive to the wiki origin loaded from `/api/config/public`. |

Deliverables: [Release 5.54.1 deliverables](archive/release-deliverables/RELEASE-5.54.1-DELIVERABLES.md).

## Release 5.54.0

| Tag | Release | Status |
|---|---|---|
| `v5.54.0` | SWOCTS Cyber Range Release 5.54.0 | Signed annotated tag: read-only exercise briefing tab and pop-out, rendered from the same sanitized markdown path with no flag or learner data. |

Deliverables: [Release 5.54.0 deliverables](archive/release-deliverables/RELEASE-5.54.0-DELIVERABLES.md).

## Release 5.53.1

| Tag | Release | Status |
|---|---|---|
| `v5.53.1` | SWOCTS Cyber Range Release 5.53.1 | Signed annotated tag: mount the host collector's `/var/lib/ocr-ha` snapshot read-only in the production and development compose. |

Deliverables: [Release 5.53.1 deliverables](archive/release-deliverables/RELEASE-5.53.1-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.53.0

| Tag | Release | Status |
|---|---|---|
| `v5.53.0` | SWOCTS Cyber Range Release 5.53.0 | Signed annotated tag: read-only HA status endpoint and Admin card, with replication/witness attention entries; the witness endpoint and host collector reference are in the HA repository. |

Deliverables: [Release 5.53.0 deliverables](archive/release-deliverables/RELEASE-5.53.0-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.10

| Tag | Release | Status |
|---|---|---|
| `v5.52.10` | SWOCTS Cyber Range Release 5.52.10 | Signed annotated tag: RangeBox proxy lookup fails closed instead of falling back to the base `.2` address, with tests for missing networks, missing subnets, and the legacy `/30` layout. |

Deliverables: [Release 5.52.10 deliverables](archive/release-deliverables/RELEASE-5.52.10-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.9

| Tag | Release | Status |
|---|---|---|
| `v5.52.9` | SWOCTS Cyber Range Release 5.52.9 | Signed annotated tag: split-layout deploy keeps `run-state`, plus the weekly threat-feed refresh helper and reviewed cadence. |

Deliverables: [Release 5.52.9 deliverables](archive/release-deliverables/RELEASE-5.52.9-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.8

| Tag | Release | Status |
|---|---|---|
| `v5.52.8` | SWOCTS Cyber Range Release 5.52.8 | Signed annotated tag: curated DShield, Blocklist.de, abuse.ch Feodo Tracker, OffSeq Mirage, and IPsum feeds in the threat-awareness snapshot, plus the split-layout release-data sync fix. |

Deliverables: [Release 5.52.8 deliverables](archive/release-deliverables/RELEASE-5.52.8-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.7

| Tag | Release | Status |
|---|---|---|
| `v5.52.7` | SWOCTS Cyber Range Release 5.52.7 | Signed annotated tag: refreshed threat-awareness snapshots from FireHOL (DB-IP Lite 2026-11) and RansomLook, with a shorter RansomLook refresh cadence. |

Deliverables: [Release 5.52.7 deliverables](archive/release-deliverables/RELEASE-5.52.7-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.6

| Tag | Release | Status |
|---|---|---|
| `v5.52.6` | SWOCTS Cyber Range Release 5.52.6 | Signed annotated tag: backend proxy reattach on the allocated `/29`, automatic TLS `:8443` workbook origin when `wiki_origin` is empty, dynamic `frame-ancestors` for enrolled and admin course wikis, regenerated API manual, and publication-audit cleanup. |

Deliverables: [Release 5.52.6 deliverables](archive/release-deliverables/RELEASE-5.52.6-DELIVERABLES.md).

Deployed to development and production on 26 November 2026.

## Release 5.52.5

| Tag | Release | Status |
|---|---|---|
| `v5.52.5` | SWOCTS Cyber Range Release 5.52.5 | Signed annotated tag: RangeBox proxy-network allocator that survives a rapid stop/start or a second lab, subnet-derived VNC peer addresses, tests for the allocator, and the production workbook origin split on 8443. |

Deliverables: [Release 5.52.5 deliverables](archive/release-deliverables/RELEASE-5.52.5-DELIVERABLES.md).

## Release 5.52.4

| Tag | Release | Status |
|---|---|---|
| `v5.52.4` | SWOCTS Cyber Range Release 5.52.4 | Signed annotated tag: workbook "Open in new tab" opens synchronously instead of being treated as a blocked popup, plus the workspace regression now confirms Stop and verifies framed workbook content. |

Deliverables: [Release 5.52.4 deliverables](archive/release-deliverables/RELEASE-5.52.4-DELIVERABLES.md).

## Release 5.52.3

| Tag | Release | Status |
|---|---|---|
| `v5.52.3` | SWOCTS Cyber Range Release 5.52.3 | Signed annotated tag: warning-text contrast token, Exercises heading level, and the evidence from a three-role automated accessibility pass at desktop and mobile widths. |

Deliverables: [Release 5.52.3 deliverables](archive/release-deliverables/RELEASE-5.52.3-DELIVERABLES.md).

## Release 5.52.2

| Tag | Release | Status |
|---|---|---|
| `v5.52.2` | SWOCTS Cyber Range Release 5.52.2 | Signed annotated tag: workbook beside the desktop with the lower pane matching the RangeBox width, workbook iframe auth ordering, feedback held until completion, a single Tools menu, and column scope on admin/instructor tables. |

Deliverables: [Release 5.52.2 deliverables](archive/release-deliverables/RELEASE-5.52.2-DELIVERABLES.md).

## Release 5.52.1

| Tag | Release | Status |
|---|---|---|
| `v5.52.1` | SWOCTS Cyber Range Release 5.52.1 | Signed annotated tag: WireGuard route-verifier fix and peer resync, a global visible focus ring, and the accent hero/contrast treatment for administrator and instructor dashboards. Deployed to development and production on 26 November 2026; VPN verification passed for 11 clients across 217 labs. |

Deliverables: [Release 5.52.1 deliverables](archive/release-deliverables/RELEASE-5.52.1-DELIVERABLES.md).

## Release 5.52.0

| Tag | Release | Status |
|---|---|---|
| `v5.52.0` | SWOCTS Cyber Range Release 5.52.0 | Signed annotated tag: consistent quiz navigation and final-submission flow across exercise knowledge checks and level quizzes, shared `QuizQuestionDots` / `QuizNavigation` / `QuizSubmitPanel` components, component tests, and a new student-guide page covering both quiz types. Deployed to development and production on 25 November 2026; 217 registered labs, production wiki rebuilt, and pre/post backups recorded. |

Deliverables: [Release 5.52.0 deliverables](archive/release-deliverables/RELEASE-5.52.0-DELIVERABLES.md).

## Release 5.51.2

| Tag | Release | Status |
|---|---|---|
| `v5.51.2` | SWOCTS Cyber Range Release 5.51.2 | Signed annotated tag: learner UI clarity for practice-exam navigation and final submission, a searchable track-grouped analyst-answer library, theme-safe Journey & mission panels with a fuller current-mission card, and matching manual/README/SECURITY/LICENSING updates. Deployed to development and production on 25 November 2026; 217 registered labs, production wiki rebuilt, and pre/post backups recorded. |

Deliverables: [Release 5.51.2 deliverables](archive/release-deliverables/RELEASE-5.51.2-DELIVERABLES.md).

## Release 5.51.1

| Tag | Release | Status |
|---|---|---|
| `v5.51.1` | SWOCTS Cyber Range Release 5.51.1 | Signed annotated tag: the 5.51.0 navigation, tools, threat-map and lab release, with the tools catalogue moved from `/tools` to `/toolbox` after nginx served the static `/tools/` directory as a 403. Deployed to development and production on 25 November 2026; 217 labs registered, post-deploy backup, restore drill and restore-drift gate at `0` passed. |

Deliverables: [Release 5.51.1 deliverables](archive/release-deliverables/RELEASE-5.51.1-DELIVERABLES.md).

## Release 5.51.0

| Tag | Release | Status |
|---|---|---|
| `v5.51.0` | SWOCTS Cyber Range Release 5.51.0 | Signed annotated tag: regrouped learner/instructor/admin navigation, the shared `/tools` catalogue with the OWASP ZAP scan planner, an interactive privacy-safe threat map, the Arkime DET-08 lab, and the `web-11-11-zap-baseline-triage` Web lab. Development-only; superseded by 5.51.1 before production because `/tools` collided with the static tool directory. |

Deliverables: [Release 5.51.0 deliverables](archive/release-deliverables/RELEASE-5.51.0-DELIVERABLES.md).

## Release 5.50.1

| Tag | Release | Status |
|---|---|---|
| `v5.50.1` | SWOCTS Cyber Range Release 5.50.1 | Signed annotated tag: live FireHOL snapshot with DB-IP Lite country attribution (`469,828` entries across `148` countries), the `--require-geoip` guard, and the threat-awareness operations runbook. Deployed to development and production on 24 November 2026; restore drill and zero-drift gate passed. |

Deliverables: [Release 5.50.1 deliverables](archive/release-deliverables/RELEASE-5.50.1-DELIVERABLES.md).

## Release 5.50.0

| Tag | Release | Status |
|---|---|---|
| `v5.50.0` | SWOCTS Cyber Range Release 5.50.0 | Signed annotated tag: tenant-isolation audit and two-tenant pilot tooling, the competency campaign plan with production drafts, the `ocr-labd` status/stop harness, and a live RansomLook snapshot. Deployed to development and production on 24 November 2026; tenant audit, restore drill, and zero-drift gate passed. |

Deliverables: [Release 5.50.0 deliverables](archive/release-deliverables/RELEASE-5.50.0-DELIVERABLES.md).

## Release 5.49.0

| Tag | Release | Status |
|---|---|---|
| `v5.49.0` | SWOCTS Cyber Range Release 5.49.0 | Signed annotated tag: migration `0067_course_content_rls` scopes the six course-owned content tables to the tenant with forced RLS and the four policies, bringing the enforced set to 47 tables. Deployed to development and production on 24 November 2026; restore drill and zero-drift gate passed. |

Deliverables: [Release 5.49.0 deliverables](archive/release-deliverables/RELEASE-5.49.0-DELIVERABLES.md).

## Release 5.48.0

| Tag | Release | Status |
|---|---|---|
| `v5.48.0` | SWOCTS Cyber Range Release 5.48.0 | Signed annotated tag: migration `0066_tenant_baseline` moves the 20 runtime `institution_id` columns and indexes into the migration graph, the models declare the missing columns, and Alembic drift reaches **0** with the restore-drift gate defaulting to 0. Deployed to development and production on 24 November 2026; post-deploy backup, restore drill, and restore-drift gate at 0 passed. |

Deliverables: [Release 5.48.0 deliverables](archive/release-deliverables/RELEASE-5.48.0-DELIVERABLES.md).

## Release 5.47.0

| Tag | Release | Status |
|---|---|---|
| `v5.47.0` | SWOCTS Cyber Range Release 5.47.0 | Signed annotated tag: `ocr-labd` read-only status plus an opt-in stop, aggregated ransomware activity from RansomLook with ADR 0009, and model alignment that reduces Alembic drift from 48 to 38 operations. Deployed to development and production on 24 November 2026; post-deploy backup, restore drill, and restore-drift gate passed. |

Deliverables: [Release 5.47.0 deliverables](archive/release-deliverables/RELEASE-5.47.0-DELIVERABLES.md).

## Release 5.46.2

| Tag | Release | Status |
|---|---|---|
| `v5.46.2` | SWOCTS Cyber Range Release 5.46.2 | Signed annotated tag: regenerates the runtime integrity manifest for the current release and adds the release-preparation checklist. Deployed to development and production on 24 November 2026. |

Deliverables: [Release 5.46.2 deliverables](archive/release-deliverables/RELEASE-5.46.2-DELIVERABLES.md).

## Release 5.46.1

| Tag | Release | Status |
|---|---|---|
| `v5.46.1` | SWOCTS Cyber Range Release 5.46.1 | Signed annotated tag: threat-awareness panel alignment with the OpenCyberRange design tokens, accessible progress bars, empty/loading/error states, and dark/light/high-contrast verification. Deployed to development and production on 24 November 2026. |

Deliverables: [Release 5.46.1 deliverables](archive/release-deliverables/RELEASE-5.46.1-DELIVERABLES.md).

## Release 5.46.0

| Tag | Release | Status |
|---|---|---|
| `v5.46.0` | SWOCTS Cyber Range Release 5.46.0 | Signed annotated tag: the `ocr-labd` host-agent spike, the first-party aggregated Threat Awareness panel with ADR 0008, the restore-drift gate, the weekly dependency-currency report, the 25 seeded legacy contract drafts, and the `psycopg 3.3.9` / `redis 8.2.0` patch bump. Deployed to development and production on 24 November 2026. |

Deliverables: [Release 5.46.0 deliverables](archive/release-deliverables/RELEASE-5.46.0-DELIVERABLES.md).

## Release 5.45.0

| Tag | Release | Status |
|---|---|---|
| `v5.45.0` | SWOCTS Cyber Range Release 5.45.0 | Signed annotated tag: database schema alignment with migrations `0063`-`0065`, removal of 24 redundant `id` index declarations, the 10 missing FK indexes, WebSocket ticket table ownership, legacy Kali column removal, descending index alignment, and the Docker host-isolation ADR and Alembic drift inventory. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.45.0 deliverables](archive/release-deliverables/RELEASE-5.45.0-DELIVERABLES.md).

## Release 5.44.0

| Tag | Release | Status |
|---|---|---|
| `v5.44.0` | SWOCTS Cyber Range Release 5.44.0 | Signed annotated tag: shared login-failure throttling through Valkey/Redis with a bounded memory fallback, cross-tenant admin scoping regression tests, and the Alembic autogenerate guard with the baseline drift guide. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.44.0 deliverables](archive/release-deliverables/RELEASE-5.44.0-DELIVERABLES.md).

## Release 5.43.1

| Tag | Release | Status |
|---|---|---|
| `v5.43.1` | SWOCTS Cyber Range Release 5.43.1 | Signed annotated tag: patch that makes the in-place deploy and installer run the pinned `ocr-lab/netprobe:1.0` helper build by path with bash, and marks the build script executable. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.43.1 deliverables](archive/release-deliverables/RELEASE-5.43.1-DELIVERABLES.md).

## Release 5.43.0

| Tag | Release | Status |
|---|---|---|
| `v5.43.0` | SWOCTS Cyber Range Release 5.43.0 | Signed annotated tag: FastAPI 0.165.0, SQLAlchemy 2.1.9, Pydantic 2.14.4, and pydantic-settings 2.16.3, plus the pinned `ocr-lab/netprobe:1.0` helper image that removes runtime package installation from the privileged network helpers. Deployed to development and production; superseded by 5.43.1 for the helper build path. |

Deliverables: [Release 5.43.0 deliverables](archive/release-deliverables/RELEASE-5.43.0-DELIVERABLES.md).

## Release 5.42.0

| Tag | Release | Status |
|---|---|---|
| `v5.42.0` | SWOCTS Cyber Range Release 5.42.0 | Signed annotated tag: learner-visible competency contract status on exercises and My Evidence, the signed-review export manifest and offline gate, the workbook cookie fix, security hardening for run state, Fernet keys, and topology input, and migrations `0061` and `0062` for index hygiene. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.42.0 deliverables](archive/release-deliverables/RELEASE-5.42.0-DELIVERABLES.md).

## Release 5.41.0

| Tag | Release | Status |
|---|---|---|
| `v5.41.0` | SWOCTS Cyber Range Release 5.41.0 | Signed annotated tag: the instructor contract-review dashboard with sign-off and a 6/12/24-month review cycle, the competency catalogue endpoint, evidence-review analytics and decision-flow corrections, lab framing and console fixes, and migration `0060_competency_reviews`. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.41.0 deliverables](archive/release-deliverables/RELEASE-5.41.0-DELIVERABLES.md).

## Release 5.40.0

| Tag | Release | Status |
|---|---|---|
| `v5.40.0` | SWOCTS Cyber Range Release 5.40.0 | Signed annotated tag: Release 6 object coverage audit, quiz competency mappings, learner-visible unmeasured rule, competency review packets, and the deterministic Capstone Builder with saved plans, versioning, and approval. Includes migration `0059_capstone_plans`. Deployed to development and production on 24 November 2026; post-deploy backup and restore drill passed. |

Deliverables: [Release 5.40.0 deliverables](archive/release-deliverables/RELEASE-5.40.0-DELIVERABLES.md).

## Release 5.39.0

| Tag | Release | Status |
|---|---|---|
| `v5.39.0` | SWOCTS Cyber Range Release 5.39.0 | Signed annotated tag: evidence appeals, learner journeys and the eight traditions, the Cyber Legacy contribution ledger and recognition, the Living Archive, standalone certification practice, and the expanded evidence operations summary. Includes migrations `0054`-`0058` and 158 reviewed question-bank items. Deployed to development and production on 24 November 2026; post-deploy backup, restore drill, and smoke tests passed. |

Deliverables: [Release 5.39.0 deliverables](archive/release-deliverables/RELEASE-5.39.0-DELIVERABLES.md).

## Release 5.38.0

| Tag | Release | Status |
|---|---|---|
| `v5.38.0` | SWOCTS Cyber Range Release 5.38.0 | Signed annotated tag: Release 6 evidence ledger and review API, recency-weighted multi-path career affinity, OSINT03 canary-token lab "Noise in the Nest", curriculum-manifest reconciliation, and the fresh-install README section. Deployed to development and production. |

## Release 5.37.1

| Tag | Release | Status |
|---|---|---|
| `v5.37.1` | SWOCTS Cyber Range Release 5.37.1 | Patch: normalize lab permissions during in-place deployment and fix the runtime integrity check for unreadable lab trees. Deployed to development and production. |

## Release 5.37.0

| Tag | Release | Status |
|---|---|---|
| `v5.37.0` | SWOCTS Cyber Range Release 5.37.0 | Signed annotated tag: Admin competency quality tab, review queue and packets, versioned rubrics, the separate `health.swocts.com` monitoring stack, Authentik OIDC, email alerts, and the in-place production deploy script. Deployed to development and production. |

## Release 5.36.0

| Tag | Release | Status |
|---|---|---|
| `v5.36.0` | SWOCTS Cyber Range Release 5.36.0 | Signed annotated tag: signed-update gate, backup and monitoring hardening, lab freshness/canary, dynamic reporting periods and forecasts, admin bundle split, and i18n/API-error groundwork. |
| `v5.35.0` | SWOCTS Cyber Range Release 5.35.0 | Previous feature release (signed annotated tag): production Authentik SSO, the AI02 multi-agent capstone, the metadata/DLP context service, DFIR-13 Velociraptor, and the publication metadata audit. |
| `v5.34.0` | SWOCTS Cyber Range Release 5.34.0 | Previous feature release (signed annotated tag): the Trailline non-human identity lab and leaked `svc-trailguard-bot` token exercise |
| `v5.33.0` | SWOCTS Cyber Range Release 5.33.0 | Previous feature release (signed annotated tag): the Trailline Security & GRC universe, a reframed AI01 stream, and the agent-hijacking lab `ai-2-1` |
| `v5.32.1` | SWOCTS Cyber Range Release 5.32.1 | Previous patch release (signed annotated tag): serve the admin QR generator from a non-static API path |
| `v5.32.0` | SWOCTS Cyber Range Release 5.32.0 | Previous feature release (signed annotated tag): registration source and QR attribution, a public usage tracker, and admin lab-completion telemetry |
| `v5.31.0` | SWOCTS Cyber Range Release 5.31.0 | Previous feature release (signed annotated tag): Cyber DNA v3 learner surface (Career affinity), consent and feature states, and clearer affinity explanations |
| `v5.30.2` | SWOCTS Cyber Range Release 5.30.2 | Previous patch release (signed annotated tag): the Cyber DNA completion backfill applies the consent gate, so a revoked learner's evidence cannot be recreated |
| `v5.30.1` | SWOCTS Cyber Range Release 5.30.1 | Previous patch release (signed annotated tag): LTI launches no longer depend on the deployment-wide SSO switch |
| `v5.30.0` | SWOCTS Cyber Range Release 5.30.0 | Previous feature release (signed annotated tag): self-service password reset, pilot workspace and RangeBox fixes, a career-target switcher, the tools drawer, privacy-first account defaults with age bands, and LTI instructor-role mapping |
| `v5.29.1` | SWOCTS Cyber Range Release 5.29.1 | Previous patch release (signed annotated tag): strip the PostgreSQL 17-only `transaction_timeout` setting from plain SQL backups so restores work on the supported PostgreSQL 15 line |
| `v5.29.0` | SWOCTS Cyber Range Release 5.29.0 | Previous feature release (signed annotated tag): lab preflight and admin health action, ECharts instructor analytics, restore and ZIP upload hardening, 211-lab content refresh |
| `v5.28.6` | SWOCTS Cyber Range Release 5.28.6 | Previous patch release (signed annotated tag): accessible admin dialogs, labelled copy controls, honest dismiss/badge affordances |
| `v5.28.5` | SWOCTS Cyber Range Release 5.28.5 | Previous patch release (signed annotated tag): topology-aware lab harness, scoped `fwctl` firewall helper, network lab test fixes |
| `v5.28.4` | SWOCTS Cyber Range Release 5.28.4 | Previous patch release (signed annotated tag): correct TRITON workstation filter in the ICS lab test |
| `v5.28.3` | SWOCTS Cyber Range Release 5.28.3 | Previous patch release (signed annotated tag): startup-time settings validation, modern declarative base, BOM and tail cleanup |
| `v5.28.2` | SWOCTS Cyber Range Release 5.28.2 | Previous patch release (signed annotated tag): Pydantic models for the remaining admin request bodies |
| `v5.28.1` | SWOCTS Cyber Range Release 5.28.1 | Previous patch release (signed annotated tag): side-effect-free user listing, single-query retention counts, request models, and generic admin errors |
| `v5.28.0` | SWOCTS Cyber Range Release 5.28.0 | Previous feature release (signed annotated tag): offline ICS/OT PCAP forensics lab plus admin event-loop, audit, reauth, and restore-safety fixes |
| `v5.27.8` | SWOCTS Cyber Range Release 5.27.8 | Previous lab-readiness patch (signed annotated tag): corrected the DevFest workbook path and refreshed the lab integrity manifest |
| `v5.27.7` | SWOCTS Cyber Range Release 5.27.7 | Previous performance patch (signed annotated tag): one JWT decode per mutation, cached middleware settings, request-scoped user reuse, and per-user spawn limits |
| `v5.27.6` | SWOCTS Cyber Range Release 5.27.6 | Previous security patch (signed annotated tag): login timing/throttling hardening, fail-closed security startup, no default LDAP admin password, and opt-in socket-proxy `EXEC` |
| `v5.27.5` | SWOCTS Cyber Range Release 5.27.5 | Previous patch release (signed annotated tag): configurable `WG_SERVER_ADDRESS` for two-host WireGuard addressing and a routed gretap mirror |
| `v5.27.4` | SWOCTS Cyber Range Release 5.27.4 | Previous patch release (signed annotated tag): homepage **Take a quiz** entry point and the `next_quiz` dashboard field |
| `v5.27.3` | SWOCTS Cyber Range Release 5.27.3 | Previous performance patch (signed annotated tag): blocking-call removal, query batching, indexes, and immutable asset caching |
| `v5.27.2` | SWOCTS Cyber Range Release 5.27.2 | Previous patch release (signed annotated tag): export/download button fix and an inline export reason |
| `v5.27.1` | SWOCTS Cyber Range Release 5.27.1 | Previous patch release (signed annotated tag): NICE provisional-mapping review action in Admin > Exercises, plus dev-only training-lab tooling and evidence |
| `v5.27.0` | SWOCTS Cyber Range Release 5.27.0 | Previous feature release (signed annotated tag): provisional NICE coverage for all 210 labs, manual navigation fix, and a dev-only training ecosystem with Moodle, Authentik, NetBox, Ralph, and Fleet |
| `v5.26.0` | SWOCTS Cyber Range Release 5.26.0 | Previous feature release (signed annotated tag): course staff assignments, privacy and audit governance dashboards, and network/platform curriculum additions |
| `v5.25.0` | SWOCTS Cyber Range Release 5.25.0 | Previous feature release (signed annotated tag): report access policy, privacy labels, small-cell suppression, and network engineering curriculum scaffold |
| `v5.24.2` | SWOCTS Cyber Range Release 5.24.2 | Previous patch release (signed annotated tag): idempotent `0044` readiness migration for the production `0043 -> 0045` jump |
| `v5.24.1` | SWOCTS Cyber Range Release 5.24.1 | Previous patch release (signed annotated tag): idempotent `0045` NICE migration for startup-created tables |
| `v5.24.0` | SWOCTS Cyber Range Release 5.24.0 | Previous feature release (signed annotated tag): NICE Framework v2.2.0 ingestion, validated lab mapping picker, and IAM/VM/SOC/platform curriculum scaffolds |
| `v5.23.0` | SWOCTS Cyber Range Release 5.23.0 | Previous feature release (signed annotated tag): live SWOCTS Hub community calendar and feed hardening |
| `v5.22.0` | SWOCTS Cyber Range Release 5.22.0 | Previous feature release (signed annotated tag): instructor calibration reviews of the provisional readiness band, review coverage, agreement by band, and band-changed signals |
| `v5.21.0` | SWOCTS Cyber Range Release 5.21.0 | Previous feature release (signed annotated tag): readiness case ownership, priority, follow-up view, and a fix for admin snapshots under forced row-level security |
| `v5.20.0` | SWOCTS Cyber Range Release 5.20.0 | Previous feature release (signed annotated tag): pilot instructor readiness calibration workflow with context flags, support actions and outcomes, flag acknowledge/snooze/dismiss, lab-health review history, and a calibration view |
| `v5.19.0` | SWOCTS Cyber Range Release 5.19.0 | Previous feature release (signed annotated tag): pilot instructor readiness dashboard with a provisional CWRS support queue, on-demand capability detail, and lab health |
| `v5.18.0` | SWOCTS Cyber Range Release 5.18.0 | Previous feature release (signed annotated tag): account email notifications and templates, career-direction check, expanded question bank and collection achievements, simulated-cloud reference stack, manual/export and RangeBox fixes |
| `v5.17.7` | SWOCTS Cyber Range Release 5.17.7 | Previous patch release (signed annotated tag): routes admin course management to the working enrollment workspace and adds a Review column for competency-contract status in Admin > Exercises |
| `v5.17.6` | SWOCTS Cyber Range Release 5.17.6 | Current patch release (signed annotated tag): production settings-ticket UX for the ceiling test, workbook Analysis Questions for all 19 pathway labs, `ad_pathfinder` and `appsec_architect` completion badges, and privacy-safe manual screenshots |
| `v5.17.5` | SWOCTS Cyber Range Release 5.17.5 | Previous documentation and verification release (signed annotated tag): documentation skill, archive and category hubs, GitHub policy files, reconciled counts, password-prompt regression suite, and bounded login input |
| `v5.17.4` | SWOCTS Cyber Range Release 5.17.4 | Previous patch release (signed annotated tag): lab discovery creates missing levels so the level-11 AD and modern-appsec labs register on an existing install; UTF-8 lab reads |
| `v5.17.3` | SWOCTS Cyber Range Release 5.17.3 | Content/security release (signed annotated tag): extends forced tenant RLS to 16 legacy learner tables (25 total) and implements the 9 Active Directory and 10 modern application-security pathway labs (210 labs total) |
| `v5.17.2` | SWOCTS Cyber Range Release 5.17.2 | Previous patch release (signed annotated tag): fixes the re-authentication dialog double-`/api` path that returned 404 and blocked re-auth-gated actions; records the completed production cutover |
| `v5.17.1` | SWOCTS Cyber Range Release 5.17.1 | Previous security/configuration release (signed annotated tag): fail-closed authorization, explicit production configuration, mandatory WireGuard key encryption, opt-in Cyber DNA/GPS/portfolio defaults, lab-outcomes contract, API manual, Code of Conduct, and release-governance documents |
| `v5.17.0` | SWOCTS Cyber Range Release 5.17 | Previous feature release (signed annotated tag): admin release/update indicator, RBAC/PBAC role editing and Moves/Adds/Changes, ATT&CK Navigator, report-based DFIR pathway, open dataset registry, and OWASP API/web/agentic validation and lab plans |
| `v5.16.0` | SWOCTS Cyber Range Release 5.16 | Previous feature release (signed annotated tag): OpenWrt appliance segmentation lab, persisted learner report snapshots, checked manual publishing |
| `v5.15.0` | SWOCTS Cyber Range Release 5.15 | Previous feature release (signed annotated tag): RangeBox launch choice and stop dialog, auth states, Cyber DNA discovery, OT scan assistant and gateway lab, Python 3.13, weekly built-image scan |
| `v5.14.0` | SWOCTS Cyber Range Release 5.14 | Previous feature release (signed annotated tag): strict cohorts, certificate design consistency, documentation click fix |
| `v5.13.1` | SWOCTS Cyber Range Release 5.13.1 | Previous patch (signed annotated tag): browser signature verification and public badge CORS |
| `v5.13.0` | SWOCTS Cyber Range Release 5.13 | Previous feature release (signed annotated tag): RemnuxBox KasmVNC, export label content, event badges and badge artwork |
| `v5.12.0` | SWOCTS Cyber Range Release 5.12 | Previous feature release (signed annotated tag): KasmVNC UbuntuBox |
| `v5.11.0` | SWOCTS Cyber Range Release 5.11 | Previous feature release (signed annotated tag): KasmVNC Kali, single-pane workspace, role-aware navigation, export data labels |
| `v5.10.0` | SWOCTS Cyber Range Release 5.10 | Previous feature release (signed annotated tag): profile badge list, name sharing, issuer URL guard |
| `v5.9.1` | SWOCTS Cyber Range Release 5.9.1 | Previous patch (signed annotated tag): badge revocation UI |
| `v5.9.0` | SWOCTS Cyber Range Release 5.9 | Previous feature release (signed annotated tag): badge admin, key rotation, public viewer |
| `v5.8.1` | SWOCTS Cyber Range Release 5.8.1 | Previous patch (signed annotated tag): badge eligibility fix |
| `v5.8.0` | SWOCTS Cyber Range Release 5.8 | Previous feature release (signed annotated tag): Open Badges 3.0 level credentials |
| `v5.7.0` | SWOCTS Cyber Range Release 5.7 | Previous feature release (signed annotated tag): real host package status in About |
| `v5.6.0` | SWOCTS Cyber Range Release 5.6 | Previous feature release (signed annotated tag): cohort enforcement, student filter, platform maintenance |
| `v5.5.0` | SWOCTS Cyber Range Release 5.5 | Previous feature release (signed annotated tag): course cohorts, exercise sets, and requirements |
| `v5.4.0` | SWOCTS Cyber Range Release 5.4 | Previous feature release (signed annotated tag): instructor cross-course overview and trends |
| `v5.3.1` | SWOCTS Cyber Range Release 5.3.1 | Previous UI patch (signed annotated tag): grouped admin navigation, Academy workbooks, IA proposal |
| `v5.3.0` | SWOCTS Cyber Range Release 5.3 | Previous feature release (signed annotated tag): System metrics and graphs |
| `v5.2.2` | SWOCTS Cyber Range Release 5.2.2 | Previous security patch (signed annotated tag): egress rule persistence |
| `v5.2.1` | SWOCTS Cyber Range Release 5.2.1 | Previous security patch (signed annotated tag): default-deny lab egress |
| `v5.2.0` | SWOCTS Cyber Range Release 5.2 | Previous production feature release (signed annotated tag): interaction audit, impersonation records, backup transports |
| `v5.1.2` | SWOCTS Cyber Range Release 5.1.2 | Previous operations patch (signed annotated tag): alert hook, SMB backup path |
| `v5.1.1` | SWOCTS Cyber Range Release 5.1.1 | Previous production patch (signed annotated tag): encrypted off-host backups, monitoring, LDAP dev fix |
| `v5.1.0` | SWOCTS Cyber Range Release 5.1 | Previous production feature release (signed annotated tag): IdP settings transfer |
| `v5.0.1` | SWOCTS Cyber Range Release 5 security patch | Previous production patch (signed annotated tag): SSO hardening and workbook framing |
| `v5.0.0` | SWOCTS Cyber Range Release 5 | Release 5 baseline (signed annotated tag) |
| `v4.0.2` | SWOCTS Cyber Range Release 4 production hotfix | Previous production hotfix (signed annotated tag): RangeBox workspace tabs |
| `v4.0.1` | SWOCTS Cyber Range Release 4 hotfix | Release 4 hotfix (signed annotated tag): login reload loop |
| `v4` | SWOCTS Cyber Range Release 4 | Release 4 baseline (signed annotated tag) |
| `v3` | SWOCTS Cyber Range Release 3 | Previous supported release (signed annotated tag) |
| `v2.7.0` | SWOCTS Cyber Range 2.7.0 | Previous release; upgrade to Release 4 (unsigned tag; documented exception) |
| `v2.6.0` | SWOCTS Cyber Range 2.6.0 | Previous release; upgrade to Release 3 |
| `v2.5.5` | SWOCTS Cyber Range 2.5.5 | Previous release; upgrade to Release 3 |
| `v2.5.4` | SWOCTS Cyber Range 2.5.4 | Previous release; upgrade to Release 3 |
| `v2.5.3` | SWOCTS Cyber Range 2.5.3 | Previous release; upgrade to Release 3 |
| `v2.5.2` | SWOCTS Cyber Range 2.5.2 | Previous release; upgrade to Release 3 |
| `v2.5.1` | SWOCTS Cyber Range 2.5.1 | Previous release; upgrade to Release 3 |
| `v2.4.1` | SWOCTS Cyber Range 2.4.1 | Previous release; upgrade to Release 3 |
| `v2.4.0` | SWOCTS Cyber Range 2.4.0 | Feature release before the 2.4.1 remediation; upgrade to Release 3 |
| `v2.1.4-professional`, `v2.1.4` | Professional 2.1.4 | Previous current line; upgrade to Release 3 |
| `v1.1.x` | Community / Academic 1.1.3 | Maintenance line for existing single-host installs |

`v5.14.0` and later releases are signed with the current release key
`68A817762C831475F00DB54E775050A4C4921814`. The public key is
`docs/release-signing-key.asc`.

## Release 5.63.14 tag record

| Item | Value |
|---|---|
| Tag | `v5.63.14` (signed annotated tag) |
| Commit | `4e6e8c56` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 30 November 2026 |
| CI | CI, Quality checks, CodeQL, Trivy, Image vulnerability scan, Security delta review, and OpenSSF Scorecard passed |
| Deployed | Development and production on `5.63.14`, Alembic `0080_beginning_level_names` |
| Rollback | `opencyberrange-backend:pre-v5.63.14`, `ocr-frontend:pre-v5.63.14` on production |
| Note | Frontend-only patch: recover a tab left open across a deploy instead of returning 404 for its replaced lazy chunks. |

## Release 5.30.2 tag record

| Item | Value |
|---|---|
| Tag | `v5.30.2` (signed annotated tag) |
| Commit | `50dde8c1` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 22 November 2026 |
| CI | CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard passed |
| Deployed | Dev and production on `5.30.2`, Alembic `0050_child_privacy_defaults` |
| Cleanup | Cyber DNA backfill now applies the consent gate; 230 rows for 12 non-consenting learners were purged |

## Release 5.30.1 tag record

| Item | Value |
|---|---|
| Tag | `v5.30.1` (signed annotated tag) |
| Commit | `b9c662ff` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 22 November 2026 |
| CI | CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard passed |
| Deployed | Dev and production on `5.30.1`, Alembic `0050_child_privacy_defaults` |
| Cleanup | `sso_enabled=false`; Moodle cURL blocked hosts narrowed to the NPM JWKS host; Cyber DNA v3 backfilled and gate-verified |

## Release 5.30.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.30.0` (signed annotated tag) |
| Commit | `298ef1e1` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 22 November 2026 |
| CI | CI, Quality checks, CodeQL, Trivy, Security delta review, and OpenSSF Scorecard passed |
| Deployed | Dev and production on `5.30.0`, Alembic `0050_child_privacy_defaults` |

## Release 5.26.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.26.0` (signed annotated tag) |
| Commit | `3e8eadff` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.26.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.26.0`, Alembic `0046_course_staff` |

## Release 5.25.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.25.0` (signed annotated tag) |
| Commit | `3f20f5b7` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.25.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.25.0`, Alembic `0045_nice_framework` |

## Release 5.24.2 tag record

| Item | Value |
|---|---|
| Tag | `v5.24.2` (signed annotated tag) |
| Commit | `2825ef54` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.24.2 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.24.2`, Alembic `0045_nice_framework` |

## Release 5.24.1 tag record

| Item | Value |
|---|---|
| Tag | `v5.24.1` (signed annotated tag) |
| Commit | `52ab322e` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.24.1 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev on `5.24.1`; superseded by `5.24.2` |

## Release 5.24.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.24.0` (signed annotated tag) |
| Commit | `feade54b` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.24.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Superseded by `5.24.2` after migration hardening |

## Release 5.23.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.23.0` (signed annotated tag) |
| Commit | `4410d915` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.23.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Superseded by `5.24.2` |

## Release 5.22.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.22.0` (signed annotated tag) |
| Commit | `a172789f` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.22.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.22.0`, Alembic `0044_readiness_case_owner` |

## Release 5.21.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.21.0` (signed annotated tag) |
| Commit | `5500f30d` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.21.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.21.0`, Alembic `0044_readiness_case_owner` |

## Release 5.20.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.20.0` (signed annotated tag) |
| Commit | `0db34282` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.20.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |
| Deployed | Dev and production both on `5.20.0`, Alembic `0043_readiness_tenant_fix` |

## Release 5.19.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.19.0` (signed annotated tag) |
| Commit | `21d42407` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.19.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |

## Release 5.18.0 tag record

| Item | Value |
|---|---|
| Tag | `v5.18.0` (signed annotated tag) |
| Commit | `8b8aae72` |
| Signature | **Good**, key `68A817762C831475F00DB54E775050A4C4921814` |
| Released | 19 November 2026 |
| GitHub release | https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.18.0 |
| CI | CI, Quality checks, CodeQL, Trivy, and OpenSSF Scorecard passed |

Key custody: the current release key has no passphrase. The private key exists
only on the offline signing workstation, and that host's disk must stay
encrypted and the machine powered off when not signing. Do not copy the private
key to a CI runner, a server, or a backup that is stored with the releases. If
the signing host is lost, retire the key and publish a replacement rather than
reusing it.

`v5.13.1`, `v5.13.0`, `v5.12.0`, `v5.11.0`, `v5.10.0`, `v5.9.1`, `v5.9.0`, `v5.8.1`, `v5.8.0`, `v5.7.0`, `v5.6.0`, `v5.5.0`, `v5.4.0`, `v5.3.1`, `v5.3.0`, `v5.2.2`, `v5.2.1`, `v5.2.0`, `v5.1.2`, `v5.1.1`, `v5.1.0`, `v5.0.1`, `v5.0.0`, `v4.0.2`, `v4` and `v4.0.1` are signed with the previous release key
`8E81B5F3FDC5F5A62B0C258791FD6FBC4ADAFDA2`, retained for historical
verification at `docs/release-signing-key-previous.asc`. The previous key's
passphrase was unavailable, so it was retired rather than revoked. `v2.7.0`
is the last unsigned annotated tag, points at `ce7c25bb`, and remains a
documented exception from before the signing gate.

## Release tag checklist

1. Confirm `versions.yaml`, `README.md`, and `/api/version` agree on the release.
2. Confirm CI, Quality checks, CodeQL, Trivy, and the supply-chain lock are green.
3. Create a signed annotated tag on the release commit:
   `git tag -s vX.Y.Z -m "SWOCTS Cyber Range X.Y.Z"`.
4. Verify the signature locally: `git tag -v vX.Y.Z`.
5. Push the tag: `git push origin vX.Y.Z`.
6. Record the tag, commit, and signature status in this file and in the release
   notes.

## Legacy wave tags

Tags `v2.1.5` through `v2.3.2` are historical wave/build tags from before the
current single-platform release model. They are not newer than `2.7.0` and
should not be used to choose a deployment. The current release number is
recorded in `versions.yaml` and returned by `/api/version`.

## Enterprise branch tags

Tags `v3.0.0` through `v3.1.2` belong to the experimental Enterprise/HA branch
and are historical. They are **not** the supported single-host platform
release. The current platform releases are the `v5.x` tags on `main`; `v5.45.0`
is the newest.
Release 4 added OIDC, SAML, and LDAP SSO. Multi-tenancy, LMS/LTI,
the per-student accommodation engine, and weekly Jeopardy-style challenge quizzes
that feed Cyber DNA are Release 5.

## Choosing a version

1. Use `main` or the latest `v5.x` tag (currently `v5.45.0`) for new installs.
2. Keep `1.1.x` only for an existing Community / Academic maintenance install.
3. Do not deploy a `v2.2.x`, `v2.3.x`, or `v3.x` tag as the current platform.
4. Check `docs/SUPPORTED-VERSIONS.md` before changing a dependency or host OS.
