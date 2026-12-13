# Release 5.65.46 deliverables

Date: 13 December 2026

Fifth slice of the `system` tab extraction: the stress tester is its own
component. `Admin.vue` drops from 14,058 to 13,751 lines.

## What moved

`AdminSystemStressPanel.vue` owns the whole run:

- **State:** `stressLevel`, `stressUsers`, `stressConcurrentSpawns`,
  `stressRunning`, `stressRunId`, `stressSections`, `stressResults`,
  `stressTerminalRef`, `stressProgressCompleted`, `stressProgressTotal`,
  `stressPhase`.
- **Functions:** `runStressTest`, `startStressPolling`, `cancelStressTest`,
  `checkActiveStressTest`, `downloadStressReport`, `stressCleanup`.

The panel checks `/admin/stress-test/active` when it mounts, so opening the
sub-tab still reattaches to a run that is already in flight, exactly as before.
It also restores the last completed run when nothing is active.

## Two behaviour notes

- **The poll timer is now cleared on unmount.** Before, `_stressPollTimer` had
  no cleanup and could keep polling after the view had gone. Leaving the sub-tab
  mid-run now stops the client polling; the backend run continues, and reopening
  the tab rejoins it through `checkActiveStressTest`. That is the same end state
  as reloading the page.
- **The sub-tab button no longer calls into the parent.** It sets
  `systemSubTab` directly, and `goToStressTester` (the capacity card's link)
  calls the panel's exposed `refresh()` when it is already mounted.

The `stressTester` module flag still gates the sub-tab button and the "Run
ceiling test" button in settings; it stays in the parent.

## Verification

- Eight component tests: restoring the last run on mount (including the level-3
  warning and the restored level), reattaching to an active run without starting
  a new one, a full run with streamed lines and finished results, cancel posting
  the run id, the PDF export's clearance reason, cleanup behind a confirmation
  with its messages surfaced, the level-4 warning and concurrent-spawns field,
  and the timer cleared on unmount.
- 218 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (47 strings moved).
- Production build and the bundle budget pass.
- No live stress run: a level-3 or level-4 run spawns real containers and is
  disruptive, so the run path was exercised with a mocked event stream only.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.
