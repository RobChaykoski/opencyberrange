# Known findings from the December 2026 affordance pass

These are verified baseline findings recorded at main commit `6cf1e070` during
the post-change affordance audit. Re-verify before treating them as open; do not
copy them as current measurements without rerunning the checks.

| ID | Severity | Area | Finding | Evidence |
|---|---|---|---|---|
| AF-01 | P0 | RangeBox | Standalone RangeBox launches but stays "Starting..." and never becomes ready. The container's `restrict_vnc` firewall allows only `10.200.0.0/16` plus loopback, while `_standalone_subnet` assigns `10.50.<octet>.0/24` and backend at `.2` is blocked from port 6080. Backend logs show websockify connection timeouts; backend status reports `running` with `ready: false`. | `docker_manager.py` standalone environment lacks `OCR_PROXY_CIDR`; container iptables showed `-s 10.200.0.0/16 ... ACCEPT` and `DROP` for port 6080. |
| AF-02 | P1 | Exercises catalogue | axe serious `color-contrast`: beginner track tag `#15803d` on `#d7ebe4` (4.03:1) and intermediate tag `#b45309` on `#eee6dc` (4.06:1). | axe run on `/exercises`; CSS `Curriculum.vue` `.track-card__tag--beginner` / `--intermediate`. |
| AF-03 | P1 | Track detail | axe serious `color-contrast`: `.lab-chapter` uses `var(--muted, #94a3b8)` at 2.45:1, `lab-status--current` 2.69:1, locked rows inherit `opacity: 0.5` dropping text to 1.5-2.3:1. Also `nested-interactive` on `.level-header[role="button"]` because it contains focusable quiz/certificate/toggle buttons. | axe run on `/exercises/detection`; CSS `TrackDetail.vue` lines around `.lab-row--locked`, `.level-header`, `.lab-chapter`. |
| AF-04 | P1 | Workbooks landing | axe serious `label-content-name-mismatch` on all workbook cards: card `aria-label="Open workbook <name>"` does not include the visible text "Open workbook <badge> <exercises> ... Start with ...". | axe run on `/workbooks`; `WorkbooksLanding.vue` line 22. |
| AF-05 | P1 | Profile - Security & privacy | axe serious `color-contrast` on "Delete my account" `.btn--danger`: `#dc2626` on `#f1f5f9` at 4.4:1 (just below 4.5:1). | axe run on `/profile?tab=security`; account deletion button. |
| AF-06 | P2 | Profile/Career GPS | Consent defaults are off for a new student; Career GPS tab can be visible through `career_atlas` while the GPS endpoint returns 403 until consent is granted. The error tells the learner to enable consent in Privacy, but there is no direct action in the empty state. | `/api/profile/gps` 403 with `ConsentRequired`; fixed UX should add a direct consent action or hide/unavailable state. |
| AF-07 | P2 | Deployment hygiene | Deploy dimension check reports `labs_missing_chapter: 20`, `labs_missing_workbook: 20`, `labs_missing_skills: 9`, `labs_missing_mitre: 9`. Nine are intentional dev-only `demotest-*` fixtures and eleven are intentional assessment/midterm labs without workbooks; document or filter explicitly so the warning stays useful. | dev deploy log; `ocr-db` query; `docs/reviews/DATA-ANALYST-SIGNOFF-2026-11.md`. |

Resolved before this baseline: direct `/profile?tab=careers` and
`/profile?tab=portfolio` links now keep the tab after loading; Career GPS
overview now shows strengths and growth areas first and splits secondary
sections behind sub-tabs.

## Remediation status (27 December 2026)

- **AF-01** fixed in `c2e75922`: standalone RangeBox receives
  `OCR_PROXY_CIDR` for its `10.50.x.0/24` network; dev launch reached
  `running` with `ready: true` immediately and stopped cleanly.
- **AF-02** fixed in `c2e75922`: light-theme success/warning/danger tokens
  updated; `/exercises` axe serious/critical = 0.
- **AF-03** fixed in `c2e75922` and `ea9e39ac`: chapter/locked-row contrast
  corrected and the level header was changed from a role=button container to a
  real button plus sibling controls; `/exercises/detection` axe = 0.
- **AF-04** fixed in `c2e75922`: workbook card accessible names now come from
  visible content; `/workbooks` axe = 0.
- **AF-05** fixed in `c2e75922`: light-theme danger token darkened;
  `/profile?tab=security` axe = 0.
- **AF-06** fixed in `c2e75922` and `ea9e39ac`: Career GPS and Portfolio
  consent errors expose a direct "Open Privacy & consent" action; consent
  defaults remain opt-in.
- **AF-07** documented as intentional: nine dev-only `demotest-*` rows and
  eleven assessment/midterm labs without workbooks; warning remains for
  visibility.
- Dark, light, and high-contrast axe checks on dashboard, exercises, track,
  workbooks, security, Career GPS, and RangeBox report zero serious/critical
  violations in the follow-up tree. Re-verify after future changes.

