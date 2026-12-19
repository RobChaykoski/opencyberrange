# Release 5.65.70 deliverables

Date: 19 December 2026

Admin settings batch save fix and passkey sign-in hardening.

## Changes

- **Guest allowlist save fix.** `Admin.vue` `saveSettings()` now builds its
  payload through `utils/settingsPayload.js`, sending only changed, editable
  settings. Unchanged phase-locked keys (`deployment_mode`,
  `data_collection_mode`) are excluded, so saving the guest lab allowlist (and
  other batch edits) no longer returns `403 phase_locked`. The helper skips
  hidden keys and masked secrets and allows clearing a setting; unit tests
  cover those cases.
- **Passkey sign-in rate limits.** `/api/auth/webauthn/login/begin` and
  `/api/auth/webauthn/login/complete` carry slowapi's event-aware per-IP
  `login_rate_limit`, matching password login. The test fixture disables the
  new router limiter, and the OWASP baseline asserts both endpoints carry the
  limit.
- **No account or credential disclosure on `/login/begin`.** Authentication
  begin no longer looks up or echoes the supplied username and always returns
  empty `allowCredentials`; the account is bound by the discoverable
  credential at completion. The old transport-echo test became an
  enumeration regression asserting known and unknown users get the same option
  shape.
- **Date-safe test.** The community events calendar archive-order test now
  checks the event list rather than the full markup, so leading-month calendar
  cells cannot make it fail depending on the current date.

## Verification

- Backend: `989 passed, 666 skipped` locally; targeted OWASP, rate-limit and
  event-burst tests passed; CI DB-backed suite green.
- Frontend: `277 passed` across 66 test files; ESLint 0 errors; a11y baseline
  passed; i18n baseline `5963` passed; bundle budget passed; production build
  succeeded.
- Release preflight: versions agree at `5.65.70`, signed lock verified against
  the pinned release key, integrity manifest stable, all seven triggered CI
  gates green on `df916384`.
- Supply chain: 969 files and 224 lab hashes match.

## Deployment

Production and development verified at `/api/version` `5.65.70` and `/health`
healthy, Alembic `0081_webauthn` (no migration). Production rollback images
`pre-v5.65.70` are present. Development deployed with
`DEPLOY_TAG=v5.65.70 bash scripts/deploy-updates.sh --platform`; production
deployed with `bash scripts/deploy-inplace.sh --tag v5.65.70`. Both rebuilt 14
wiki sites.
