# Release 5.65.20 deliverables

Date: 10 December 2026

A user-interface patch. It restores visible keyboard focus, makes the
collapsible headers operable without a mouse, stops toasts from overwriting
each other, and separates a finished lab session from a connection failure.

## Focus and keyboard

- The shared `:focus-visible` ring is no longer suppressed. Every
  `outline: none` rule that removed it is gone, including the info tip and the
  threat-map markers.
- The track level header, the instructor assignment header, the instructor lab
  name, and the instructor dashboard health bar are keyboard reachable and
  respond to Enter and Space. The expanders expose `aria-expanded`.

## Toasts

- Messages queue instead of overwriting each other.
- Errors stay until dismissed; every toast has a close button.
- The auto-dismiss timer pauses while the toast is hovered or focused.
- Errors use `role="alert"`; other messages use `role="status"`.

## RangeBox

- A finished session is a distinct state: "Session ended", with the note that
  completed work is saved and an **Extend session** action backed by
  `POST /api/labs/extend`. Connection failures keep their own Reconnect state.
- The remaining time is announced at 10, 5, and 1 minute, and a hidden live
  region reports flag results, copied target addresses, and connection changes.
- The clipboard panel is split into **Send to desktop** and **Bring back from
  desktop** groups; the toolbar toggle exposes `aria-expanded` and
  `aria-controls`.
- The fullscreen label is spelled out, the loading spinner is decorative, the
  reconnect message names the attempt limit, and an unavailable image says
  "Not installed" next to the disabled option.

## Passkey and migration fixes carried from 5.65.19

5.65.19 introduced mandatory MFA and opt-in passkeys on development. It is not
promoted to production; these fixes ship here instead.

- A gated admin or instructor can register a passkey without enrolling TOTP
  first; `/api/auth/webauthn/*` stays reachable while the account is gated.
- Stored transport hints are converted to `AuthenticatorTransport` before the
  library serialises the authentication options, which fixes passkey sign-in.
- Migration `0081_webauthn` inspects the schema before creating tables, because
  startup `create_all` can create them first. The downgrade is guarded too.

## Verification

- Frontend: 136 passed (three new toast tests), production build succeeds.
- Backend unchanged; the full suite runs in CI.
- Signed supply-chain lock covers 915 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

Migration `0081_webauthn` adds the passkey tables; on an installation coming
from 5.65.18 it runs during startup, and development was stamped manually after
the first attempt exposed the unguarded version. Both images are rebuilt for the
version bump; no lab images change.
