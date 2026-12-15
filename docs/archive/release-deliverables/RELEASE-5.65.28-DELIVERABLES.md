# Release 5.65.28 deliverables

Date: 10 December 2026

The first slice of the Admin users-tab split, plus the destructive-action fix
for that panel.

## Import / Export users extracted

`AdminUserTransferPanel.vue` now owns the user export and import panel that used
to sit inline in `Admin.vue`:

- Its own expansion state, file handling, preview/import calls, and result
  rendering.
- Styles are scoped to the component, so the admin stylesheet no longer needs
  them for this block.
- It is loaded with `defineAsyncComponent`, so the panel's markup and logic are
  not part of the admin entry chunk until the users tab is used.

The rest of the users tab (create form, filters, table, pagination, edit and
details modals) stays in `Admin.vue` for now; this is the low-risk first cut.

## Destructive action

The import used the browser's `confirm()`. It now uses `ConfirmDialog` with the
file name and whether existing usernames will be updated or skipped, an
**Import accounts** confirm label, and a busy state.

## Verification

- Frontend: 141 passed, including a new test that the panel expands to both
  export and import; the production build succeeds; lint has no errors.
- Signed supply-chain lock covers 922 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
