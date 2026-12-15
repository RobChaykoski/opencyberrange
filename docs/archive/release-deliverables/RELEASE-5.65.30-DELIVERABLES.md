# Release 5.65.30 deliverables

Date: 10 December 2026

The last authentication-hardening item: recovery codes are now reachable from
the account UI, with a one-time display, a download, and an explicit
acknowledgement.

## Recovery-code delivery

Profile → Security, inside the MFA section, now has:

- a **Generate recovery codes** action for accounts with MFA enabled (the
  backend already requires recent reauthentication, so the existing reauth
  dialog applies);
- a one-time panel with the codes, the expiry date, and a warning that they will
  not be shown again;
- **Download codes**, which writes a plain-text file in the browser with the
  account, generation time, expiry, and codes;
- a required **I have stored these codes** checkbox before **Done** closes the
  panel.

The codes are never emailed. The mailbox is already a password-reset channel and
should not become a second factor.

The backend endpoints, hashing, single-use consumption, TTL, and set
replacement are unchanged; this release only exposes them.

## Verification

- Frontend: 141 passed; the production build succeeds; lint has no errors.
- Signed supply-chain lock covers 922 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
