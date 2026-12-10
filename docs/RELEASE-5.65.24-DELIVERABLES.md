# Release 5.65.24 deliverables

Date: 10 December 2026

A multi-tab authentication patch.

## Refresh-token coordination

The server rotates refresh tokens and treats a replay as theft: the whole
family is revoked. Two tabs refreshing at the same time used to do exactly that,
signing the browser out mid-lab. The client now:

- elects a single refresh leader across tabs through a short-lived
  `localStorage` lock (owner id + timestamp, stale after 15 seconds);
- makes other tabs wait for the token to change, then reuse it instead of
  refreshing;
- retries a 401 once with the newer token when another tab has already rotated;
- adopts the stored token when a refresh fails because a sibling won the race;
- clears the lock and the impersonation marker on `clearSession`.

The backend's strict reuse detection is unchanged; this prevents the client
from presenting the same token twice.

## Impersonation across tabs

Impersonation flags live in `sessionStorage`, which a new tab cannot read, while
the impersonated token lived in shared `localStorage`. A tab opened during
impersonation therefore acted as the learner with no banner and no exit path.
The shared storage now carries an `ocr_impersonation_active` marker; a tab that
has the token but not the session flag clears the session and returns to sign-in
instead of acting silently. The marker is removed on exit, on the 401 recovery
path, and on logout.

## Not in this release

- Periodic `/auth/me` revalidation for role changes (UX only; the backend
  enforces roles).
- Optimistic-concurrency (`updated_at` / 409) for concurrent admin edits.

## Verification

- Frontend: 136 passed; the production build succeeds; lint has no errors.
- Two-tab refresh race exercised on development with a shared browser context:
  both tabs invalidated, both reloaded, neither is signed out.
- Signed supply-chain lock covers 916 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

No migration. Alembic stays at `0081_webauthn`. Both images are rebuilt for the
version bump; no lab images change.
