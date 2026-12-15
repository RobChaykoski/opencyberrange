# Release 5.65.66 deliverables

Date: 15 December 2026

Admin guest-access settings, UI failure handling, and deployment onboarding.

## Changes

- **Guest access settings.** The admin API and Admin panel expose guest-access
  configuration with defaults that fail closed (`guest_access_enabled` false);
  the backend helper controls settings validation and runtime gates.
- **Course list failures.** Course load errors are surfaced instead of being
  hidden behind an empty list.
- **Prebuild banner.** Dismissal persists across reloads.
- **Onboarding and deployment docs.** Added the code-hosting/SSO/registry
  guide, Forgejo-on-Unraid deployment kit, HTTPS notes, and internal-address
  scrubbing for public documentation.

## Verification

- Backend: `986 passed, 666 skipped` (database-backed tests skip locally).
- Frontend: `267 passed`; ESLint `0 errors`.
- Documentation gates: links (1460 Markdown files), publication audit (0
  findings), OpenAPI export check, and Release 6 coverage gate passed.
- Release preflight: versions agree, lock signed by the release key, integrity
  manifest stable, all seven CI gates green on `9e0830fb`.

## Deployment

Production and development both verified at `/api/version` `5.65.66` and
`/health` healthy, Alembic `0081_webauthn`. Production rollback images
`pre-v5.65.66` are present.
