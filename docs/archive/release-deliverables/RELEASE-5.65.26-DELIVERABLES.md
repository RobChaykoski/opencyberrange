# Release 5.65.26 deliverables

Date: 10 December 2026

An admin-experience patch. The admin area now opens on a short list of what
needs attention instead of the full user table.

## Needs attention landing

- A new **Needs attention** tab is the default admin view. It sits under an
  Overview group ahead of People, Learning, Operations, and Configuration.
- Cards show pending approvals, locked accounts, and active labs, and link to
  the Security console, System health, and Content quality.
- Pending and locked cards take an alert border only when the count is above
  zero, so a quiet platform looks quiet.
- The landing is an async component; the existing tabs and their data loading
  are unchanged.

## Verification

- Frontend: 140 passed, including the attention-panel rendering and navigation tests; the production build succeeds; lint has no errors.
- Signed supply-chain lock covers 920 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
