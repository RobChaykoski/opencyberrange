# Release 5.65.29 deliverables

Date: 10 December 2026

A session-truthfulness patch. Open tabs now re-read the account identity on a
slow cadence instead of trusting the role captured at sign-in forever.

## Identity revalidation

- While a session is authenticated, the app fetches `/api/auth/me` once at start
  and then every five minutes. The stored user object is replaced and the shell
  re-renders when it differs.
- Returning to a tab after at least a minute also triggers a refresh, so a role
  change or a disabled account is visible without a reload.
- Hidden tabs do not poll. A 401 is left to the existing interceptor, which
  refreshes the token or signs out.
- The server remains the authority for every request; this only keeps nav,
  dashboards, and the impersonation banner honest.

## Verification

- Frontend: 141 passed; the production build succeeds; lint has no errors.
- Signed supply-chain lock covers 922 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
