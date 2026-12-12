# Release 5.65.44 deliverables

Date: 12 December 2026

Third slice of the `system` tab extraction: the health and metrics sub-tabs are
now their own components, and the release check became shared state rather than
markup passed down. `Admin.vue` drops from 15,316 to 14,620 lines.

## What moved

`AdminSystemHealthPanel.vue` owns the install-aware status view: the release
panel, this instance's identity card, the minimal HA card, and the status grid.
It took the state that only that view used:

- `systemStatus`, `systemStatusLoading`
- `haStatus`, `haStatusLoading`, `haStatusError`
- `instanceIdentity`, `instanceIdentityLoading`
- `fetchSystemStatus`, `fetchInstanceIdentity`, `fetchHaStatus`

`AdminSystemMetricsPanel.vue` owns the metrics window: the hour selector, the
eight metric cards, `sparkPoints`/`pctSeries`/`metricCards`, the sample action,
and the 60-second refresh. Because the shell renders it with `v-if`, the old
`systemSubTab` watcher and `metricsTimer` bookkeeping are gone; the panel starts
the timer on mount and clears it on unmount.

`composables/useReleaseCheck.js` holds `releaseCheck`, `releaseCheckLoading`,
`releaseCheckError`, `releasePanelOpen`, `releaseStatusLabel`, `releaseDocUrl`,
and `fetchReleaseCheck` as module-level shared state. The check is not
health-tab-local: the page banner above every tab and the needs-attention list
both read it. The shell keeps the 15-minute poll; the panel renders the detail.

## How the pieces talk

- The health panel emits `status-loaded` after a successful status fetch, and
  the shell re-reads the same endpoint for the header health dot. This is the
  old behaviour (`fetchSystemStatus` used to call `fetchDashboardHealth`).
- The status card's **Open Integrity** button emits `open-integrity`; the shell
  switches the sub-tab.
- A failed status load emits `notify`, which the shell routes to its toast —
  the same message and type as before.
- `createBackup`, `restoreBackup`, and `uploadRestoreBackup` used to call
  `fetchSystemStatus()`. They now call `systemHealthRef.value?.refresh()`, which
  is a no-op when the health sub-tab is not mounted, so the refresh only happens
  when it can be seen.
- `openHealth()` sets the sub-tab and calls the same `refresh()`; on a fresh
  mount the ref is null and the panel's `onMounted` does the work.

## Styles

The moved rules went with the markup (`release-panel-*`, `security-check-*`,
`security-overall-*`, `health-inline*`, `health-dot*`, `metrics-*`,
`metric-card-*`, `expand-btn`/`expand-icon`). They were deleted from
`Admin.vue` only where nothing else in that file used them: `health-dot` and
`expand-*` stay there because the header dot and the backups accordion still
use them. Panel-local copies of `panel-header`, `section-title`,
`section-desc`, `empty-state`, and the health dot follow the pattern set by
5.65.41 and 5.65.43.

## Verification

- Fifteen new component tests: health (fetch set, rendered items with details
  and commands, the all-green inline state, `status-loaded`, `open-integrity`,
  release panel with upgrade-path toggle, failed HA check, exposed refresh) and
  metrics (default window, eight cards and values, sparkline points, window
  change, sample-then-reload, failed load, one timer started and cleared).
- 201 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (24 strings moved between files, recorded in the baseline).
- Production build and the 600 KB chunk budget pass.
- CI, Quality, CodeQL, Trivy, Scorecard, and the security delta review are green
  at `2177ac50`.
- No live admin capture: both production administrators are MFA-gated, so the
  before/after screenshot comparison used for earlier slices was not possible.
  The markup was moved verbatim and the component tests assert the rendered
  states instead.

## Notes

- Observed and deliberately not changed: the `Installed …` / `Latest …` spans in
  the release panel carry `class="security-badge"`, but that class is only
  defined inside `SecurityCenter.vue`'s scoped styles, so they render as plain
  text. The behaviour is identical to 5.65.43; fixing it is a visual change and
  belongs in a slice that can be reviewed as one.
- `openMetricsTab` is gone; the sub-tab button now sets `systemSubTab` directly.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.
