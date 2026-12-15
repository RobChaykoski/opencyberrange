# Release 5.65.17 deliverables

Date: 10 December 2026

A naming patch. The career-navigation feature is called **Career GPS**
everywhere a person reads it. No behaviour, API, data, or schema changes.

## What changed

- User-visible strings now say Career GPS: page titles, navigation and empty
  states, permission descriptions, consent labels and notices, the workbook, the
  manual pages, and every document that names the feature.
- The schema document is renamed to `docs/CAREER-GPS-SCHEMA.md`, with its links
  updated and the documentation map regenerated.
- `CHANGELOG.md`, `PRIVACY.md`, `SECURITY.md`, `RELEASE_NOTES.md`, and the
  overview pack now use the new name.

## What did not change

- The stored identifier stays `cyber_gps`. Consent states, revocations, audit
  rows, and permission keys already reference that id, so renaming it would
  orphan live records; only the label is user-visible. The reason is recorded in
  a comment in `platform/backend/app/consent/registry.py`.
- The routes stay `/api/navigation/position` and
  `/api/navigation/route/{role_id}`, with the same consent gate and the same
  `403` plus `X-Consent-Status` behaviour on revocation.
- No migration. Alembic stays at `0080_beginning_level_names`.
- No evidence, affinity, gating, or calibration change.

## Why

The 5.65.16 navigation contract made this surface about career position and
routes across 13 pathway roles, not only about a cyber-specific score. The name
now matches what the feature does, and what learners and instructors already
call it.

## Verification

- Backend: 949 passed, 654 skipped locally (the DB-backed tests need
  `TEST_DATABASE_URL`); the full suite runs in CI.
- Frontend: 133 passed.
- `npm audit`: 0 vulnerabilities.
- Signed supply-chain lock covers 908 files and 223 lab hashes.
- OpenAPI export (543 paths / 607 operations), API manual, documentation map,
  content-alignment, publication audit, and release-proof gates pass.

## Deployment

No migrations. Alembic stays at `0080_beginning_level_names`. Both images are
rebuilt for the version bump; no lab image changes. The wiki is rebuilt to
publish the renamed pages.
