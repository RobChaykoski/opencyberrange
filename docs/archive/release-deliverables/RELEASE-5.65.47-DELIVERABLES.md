# Release 5.65.47 deliverables

Date: 13 December 2026

Sixth slice of the `system` tab extraction — and the first one that is not a
straight move. The exercise tester is a single run with two views: the System
panel and the inline quick-test row on the Exercises tab. Extracting the panel
alone would have left the row reading state the panel had taken with it.

## The shared run

`composables/useExerciseTester.js` owns the run as module state, the same pattern
as `useModules` and `useReleaseCheck`:

- **State:** `running`, `cancelling`, `sections`, `complete`, `results`,
  `runId`, `progress`, `progressCurrent`, `progressTotal`, `progressStarted`,
  `labDurations`, and `quickTestSlug`.
- **Behaviour:** `startRun(slugs)`, `startQuickRun(slug)`, `cancel()`,
  `checkActive()`, `fetchResults()`, `clearResults()`, `report(slug)`.
- **Seams:** `setNotifier(fn)` so the page keeps its toast channel, and
  `registerTerminal(ref)` / `unregisterTerminal(ref)` so the event stream
  scrolls whichever terminal is on screen — the panel's or the row's.

`quickTestSlug` lives here because it is run identity, not layout: it is what
decides whether the Exercises tab shows a test row, and it is restored from the
active run after a reload.

## What moved where

- **`AdminSystemTesterPanel.vue`** — the panel view, plus the catalogue, the four
  filters, the search, the selection, and the week dividers. It loads the
  catalogue and the saved results on mount and registers its terminal.
- **`Admin.vue`** — keeps the quick-test row, its terminal ref, and the aliases
  that let the row's template read the shared run unchanged. It sets the
  notifier once on mount and stops the poll on unmount.
- **Deleted from the parent:** the tester state block, the five computeds, and
  `fetchTesterLabs`, `fetchTesterResults`, `clearTesterResults`,
  `runExerciseTestAll`, `_processTestEvents`, `_startPolling`, `runQuickTest`,
  `runExerciseTest`, `cancelExerciseTest`, `checkActiveTestRun`, and
  `generateTestReport`.

`Admin.vue`: 13,751 → 13,283 lines.

## Two behaviour notes

- **The poll now stops when the admin page unmounts.** Before, the timer lived in
  the page and nothing cleared it, so it could keep polling after the view was
  gone. Leaving the page mid-run now stops the client polling; coming back
  reattaches through `checkActive()`. The backend run is untouched.
- **One stream, one scroll target set.** Registering terminals rather than each
  view scrolling itself means the row and the panel cannot disagree about which
  terminal is live.

## Verification

- Six panel tests: catalogue and saved results, search and track filters, a full
  run with streamed lines and the lab header, cancel posting the run id, the
  report's clearance reason, and Clear Output.
- Three composable tests: reattaching a single-lab run and pointing
  `quickTestSlug` at it, starting a quick run, and refusing an empty selection.
- 227 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (32 strings moved).
- Production build and the bundle budget pass.
- No live tester run: starting one spawns lab containers, so the stream was
  exercised with mocked events. The quick-test row itself was not opened in a
  browser (admin MFA gate); the composable tests cover the state it reads.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.
