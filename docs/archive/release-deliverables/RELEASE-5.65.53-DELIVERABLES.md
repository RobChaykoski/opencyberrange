# Release 5.65.53 deliverables

Date: 13 December 2026

The final fix in the user-details modal chain. **5.65.49 through 5.65.52 are
development-only**; this is the release that ships the modal to production.

## What was wrong

`Admin.vue` defines `.modal { max-width: 400px }` twice, and the second
definition sits after `.modal--xlarge`. Copied in order, the 400 px cap won, so
the account dialog rendered as a narrow column: the four stat cards wrapped and
their labels broke mid-word.

The component now carries `.modal.modal--xlarge { max-width: 1100px }`, which
outranks both base rules regardless of order.

## Verification

- The capture on development shows the dialog over the users table with its
  backdrop, the badge row, the four stat cards side by side, and the
  Account / Active sessions two-column grid.
- 8 component tests, 240 frontend tests, lint 0 errors, build and bundle budgets
  pass.
- No migration; no lab images.

## Deployment

Frontend only.
