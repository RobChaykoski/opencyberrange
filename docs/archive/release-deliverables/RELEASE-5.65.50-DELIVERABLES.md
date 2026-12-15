# Release 5.65.50 deliverables

Date: 13 December 2026

A fix for **5.65.49**, which is development-only and superseded by this release.
The user-details modal shipped missing its dialog base rules.

## What went wrong

The modal's styles were lifted out of `Admin.vue` by a one-off script that kept
rules matching a list of class names. The list named `modal--xlarge` but not
`modal` or `modal-overlay`, so the component rendered:

- without `position: fixed; inset: 0` — the dialog sat inline in the page flow
  instead of over it,
- without the dark backdrop, and
- without the `z-index` that puts it above the page.

The capture reported success because it waited for the *title*, and a title is
visible even when its dialog is unstyled and off-screen. That is the same
failure mode as the UI smoke that reported success while testing nothing: a
check that cannot fail is not a check.

## The fix

- The dialog base rules are in the component: `.modal-overlay`, `.modal`,
  `.modal-title`, `.modal-subtitle`, `.modal-actions`, `.modal .form-input`,
  and the `.fade-*` transition. The duplicated overlay rule in `Admin.vue`
  (z-index 100) is not copied, so only the z-index 1000 version applies.
- **The capture now fails when the overlay does not cover the viewport.** After
  opening the modal it requires `.modal-overlay` to be visible and its bounding
  box to be at least 80% of the viewport's width and height. An inline or
  unpositioned dialog cannot pass that.

## Verification

- The capture against 5.65.49 was a false pass; re-running it on this release is
  the acceptance test, and it must show the dialog over the users table.
- Seven component tests still pass (they assert behaviour, not layout — which is
  exactly why they did not catch this).
- 239 frontend tests pass; lint reports 0 errors; string budget unchanged at
  5937.
- Production build and the bundle budget pass.

## Deployment

Frontend only. No migration; no lab images.
