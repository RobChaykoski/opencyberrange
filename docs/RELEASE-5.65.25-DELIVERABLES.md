# Release 5.65.25 deliverables

Date: 10 December 2026

A reliability patch. It turns an uncaught rendering error from a blank page into
a recoverable one.

## Error boundary

- `AppErrorBoundary.vue` wraps the router view on the authenticated, guest, and
  bare layouts. It captures descendant render and lifecycle errors with
  `onErrorCaptured` and shows a "Something went wrong" panel instead of a blank
  SPA.
- The panel says saved progress and evidence are unaffected, shows the error
  message in small print, and offers **Reload page** and **Back to dashboard**.
- `app.config.errorHandler` logs uncaught errors and dispatches `ocr:app-error`,
  so an error outside the router view (for example in the sidebar) still reaches
  the boundary.

## Verification

- Frontend: 136 passed; the production build succeeds; lint has no errors.
- Signed supply-chain lock covers 917 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
