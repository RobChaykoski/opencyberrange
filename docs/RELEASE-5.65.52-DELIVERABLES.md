# Release 5.65.52 deliverables

Date: 13 December 2026

Completes the user-details modal extraction. **5.65.49, 5.65.50, and 5.65.51 are
development-only**; this release is the first that ships the modal to
production.

## What was still wrong

The style lift matched class names exactly, so it copied `.user-modal` but none
of the `.user-modal__*`, `.user-stat__*`, `.user-panel__*`, `.user-fact__*`, or
`.user-session__*` element rules. The dialog opened and closed correctly, and its
content rendered, but the badges ran together, the stat cards stacked as plain
blocks, and the two-column grid collapsed.

The second pass matched by **prefix** (`user-`, `modal`, `status-badge`,
`session-status`, `data-table`, `table-container`, `cell-`, `fade`) and added the
112 missing rules.

## Verification

- 8 component tests pass; 240 frontend tests overall; lint 0 errors.
- Production build and bundle budget pass.
- Acceptance: the capture on development shows the dialog over the users table
  with its backdrop, the badge row, the four stat cards in a row, and the
  two-column Account / Active sessions grid.

## Deployment

Frontend only. No migration; no lab images.
