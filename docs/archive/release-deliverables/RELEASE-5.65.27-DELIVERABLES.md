# Release 5.65.27 deliverables

Date: 10 December 2026

An admin-experience patch. The admin area opens on a short list of what needs
attention, and the old stat strip no longer duplicates it.

`5.65.26` was development-only: the landing rendered correctly, but the legacy
stats strip still appeared above it. That strip is hidden on the landing here.

## Needs attention landing

- **Needs attention** is the default admin tab, under an Overview group ahead
  of People, Learning, Operations, and Configuration.
- Cards show pending approvals, locked accounts, and active labs, and link to
  the Security console, System health, and Content quality.
- The legacy stats strip (health, pending, locked, active exercises, VPN peers)
  is hidden on the landing and still appears on the other tabs.
- Alert borders appear only when a count is above zero.

## Verification

- Frontend: 140 passed, including the attention-panel rendering and navigation
  tests; the production build succeeds; lint has no errors.
- Loaded `/admin` on development as a temporary MFA-enrolled administrator:
  six cards rendered, the Overview group was active, and the duplicate strip
  was gone. The account was reverted afterwards.
- Signed supply-chain lock covers 920 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
