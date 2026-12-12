# Release 5.65.43 deliverables

Date: 12 December 2026

Second slice of the `system` tab extraction: data integrity is now its own
component, with its own state.

## What moved

`AdminSystemIntegrityPanel.vue` owns the ledger view — the summary banner, the
five metrics, the unattributed-writes table, and the review form — plus the
state that only it used:

- `dataIntegrity`, `dataIntegrityLoading`, `dataIntegrityError`
- `reviewForms`, `reviewSaving`, `reviewMessage`, `reviewError`
- `integrityDecisions`, `reviewKey`, `reviewForm`, `syncReviewForms`,
  `integrityDecisionLabel`, `submitIntegrityReview`
- `fetchDataIntegrity`

The styles moved with the markup (`integrity-*`, the badge modifiers, the
review form, the schedule card, and the 640 px metric breakpoint), because a
parent's scoped styles do not reach a child. The shared classes the panel uses
(`panel-header`, `section-title`, `section-desc`, `btn` variants, `form-input`
variants, `empty-state`) moved as copies, exactly as the software panel did in
5.65.41.

## One helper promoted

`formatDate` lived in `Admin.vue` and the panel needs it for three timestamps.
It moved to `utils/timezone.js`, beside `getUserTimeZone()`, and both callers
import it. The behaviour is unchanged, including the rule that a naive value is
treated as UTC.

## Behaviour

- The panel fetches when it mounts. The sub-tab is rendered with `v-if`, so
  opening System → Integrity loads the ledger exactly as before; the sub-tab
  button and the needs-attention card no longer call into the parent.
- Review validation, the request body, the error text, and the refetch after a
  successful review are unchanged.
- Reopening the already-selected sub-tab no longer refetches; the Refresh button
  does. This matches the software panel.

## Verification

- Seven component tests: summary and metrics, a form only for unreviewed rows,
  the confirmation gate, the ten-character note gate, the successful POST and
  refetch, the failed-load path, and the header refresh.
- 186 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (46 strings moved file, the baseline records the move).
- Build and bundle budgets pass.
- No live admin capture: both production administrators are MFA-gated, so the
  before/after screenshot comparison used for earlier slices was not possible.
  The template, markup, and styles were moved verbatim, and the component tests
  assert the rendered states instead.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images.
