# Release 5.65.51 deliverables

Date: 13 December 2026

A one-line fix for **5.65.50**, which is development-only and superseded by this
release.

## What went wrong

```html
<div v-if="open" class="modal-overlay" v-modal-dialog="requestClose()" ...>
```

`v-modal-dialog` expects a handler **reference**. Writing `requestClose()`
invokes it during render, so every render of the modal emitted `close`, the page
set `showUserDetailsModal = false`, and the dialog unmounted in the same tick it
mounted. The users table looked normal; the modal simply never appeared.

`closing` now passes `requestClose`.

## Why the guards missed it

- **Component tests** asserted the dialog's content while mounted; they never
  asserted that it stays mounted, and nothing rendered the directive's effect
  because `v-modal-dialog` is a real directive.
- **The capture** could not see it: the previous strengthened check required the
  overlay's bounding box, but the overlay was already gone by then. The title it
  first waited for belonged to the fragment's brief life.

## What is now covered

- A component test asserts **no `close` on render** and that the overlay is
  present, which fails for an invoked handler.
- The capture requires the overlay to exist, to cover ≥80% of the viewport, and
  it screenshots the viewport as well as the page, so a dialog that flashes and
  disappears cannot be recorded as a pass.

## Verification

- 8 component tests for the modal, 240 frontend tests overall; lint 0 errors;
  string budget unchanged at 5937.
- Production build and bundle budget pass.
- The acceptance test is the capture on development: the details dialog must be
  visible over the users table, with its backdrop.

## Deployment

Frontend only. No migration; no lab images.
