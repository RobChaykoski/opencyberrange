# Documentation update backlog

Last reviewed: **22 December 2026** (Release `5.65.78`). This is the persistent
hand-off list for the next documentation pass so decisions and known gaps do not
depend on chat memory. Verify live state against the signed tag, `versions.yaml`,
and `docs/COUNTS.md` before editing.

## Completed in the 22 December pass

- `Manual-Lite/`:
  - `index.md`, `VERSIONS.md`, prerequisites, architecture, system requirements,
    browsing exercises, profile, Career Atlas/Momentum, knowledge checks,
    admin overview, lab management, disk management, platform settings,
    professional, and enterprise pages updated to Release `5.65.78`.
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
    [Student Lab Workspace MVP](STUDENT-LAB-WORKSPACE-MVP.md), and this backlog.
  - Removed the stale generated `docs/_project_overview.zip`.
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
    `docs/status-hosts.json` expected versions to `5.65.78`.
  - Refreshed `docs/MANUAL-SCREENSHOTS.md` for `UI_BROWSER_EXECUTABLE`, the
    external-credentials capture, the admin attention landing, and current
    counts. Regenerated the documentation register with
    `documentation_map.py --write`.

## Next documentation pass

1. **Refresh the two Career GPS screenshots**:
   `Manual-Lite/02_Student_Guide/img/profile-cyber-gps.png` and
   `profile-cyber-gps-signal.png` were skipped because the demo student's
   `cyber_gps` consent is revoked. Use a consenting synthetic demo account in a
   development capture; do not fabricate consent for a real account or publish
   unmasked data. Also confirm the Career Atlas figure still matches after
   external credentials are added.
2. **Re-capture admin modal figures whose selectors drifted**:
   `admin-edit-lab.png`, `admin-edit-compose.png`, `admin-create-lab.png`, and
   `admin-disk.png` were not recaptured in the 22 December pass. The admin
   overview, users, pending, locked, exercises, tracks, settings, features,
   support, monitoring, activity, system, and impersonation images were
   refreshed. Update the screenshot script selectors against the current admin
   markup and capture Disk Management from the System health header.
3. **Manual consistency sweep still worth doing**:
   - Check every `Manual-Lite` page for release-specific wording after 5.65.78;
     some long-lived pages still describe older 2.x/3.x-era details even when
     the core workflow is unchanged.
   - Verify screenshot captions match the current UI labels (for example admin
     **Exercise library** vs older **Exercises** wording).
   - Keep generated `Manual-Lite/11_API_Reference/index.md` regenerated from
     `scripts/generate-api-manual.py`; never hand-edit it.
4. **Docs register maintenance**:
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
5. **Onboarding checks to keep in routine**:
   - Run `python scripts/check-links.py .onboarding-docs` after edits.
   - Update `.onboarding-docs/` in the same release when a route, service,
     migration head, or runtime version changes.
   - Keep the link from `.onboarding-docs/frontend/features/lab-workspace` to
     the workspace MVP plan current as the plan evolves.
6. **Documentation of the next UI change**:
   - When the workspace MVP/rangebox fixes land, update
     `Manual-Lite/02_Student_Guide/06_Working_Inside_a_Lab.md`,
     `04_Admin_Guide/29_Cyber_DNA_And_RangeBox.md`,
     `Manual-Lite/VERSIONS.md`, and the onboarding lab-workspace page together.
   - Add release notes to `CHANGELOG.md` and `docs/RELEASES.md` (the last
     releases used one entry per release).

## Open UI/content items to carry into the next implementation pass

These are the actionable items from
[All-pages skill review and recommendations](reviews/ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
that need documentation updates when fixed:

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
- Consider the unaddressed frontend recommendations from the 5.65.78 review:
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
