# Release 5.65.48 deliverables

Date: 13 December 2026

Seventh and final `system` tab slice: the shell. The panel is now a component
that owns its own sub-tab strip, and the seven sub-tab panels hang off it.

This release also adds the **admin capture path** the panel has been missing
since 5.65.41: a real-browser check that opens every System sub-tab and fails
when one does not render.

## The shell

`AdminSystemTab.vue` owns the panel wrapper, the sub-tab strip, the seven panel
components, and the `exerciseTester` / `stressTester` gates. Two things cross the
boundary:

- **Toasts.** Child panels emit `notify`; the shell re-emits it, and the page
  routes it to its toast channel. The page keeps one `showAlert`.
- **The header health dot.** The health panel emits `status-loaded`; the shell
  re-emits it and the page re-reads `/admin/system/status`.

The callbacks that used to reach into the panels now go through
`defineExpose`: `refreshHealth()` (after a snapshot or restore) and
`refreshStress()` (the capacity card's link).

**Selected sub-tab.** It moved to `composables/useSystemTab.js` as module state,
for two reasons: it must survive leaving the System tab and coming back (which
is how it behaved while it lived in the page), and four entry points set it
before the tab has mounted — the release banner, the attention list, the
capacity card, and the legacy `?tab=tester` alias.

`Admin.vue`: 13,283 → 13,234 lines. The page now holds no System view code at
all.

## The admin capture path

The MFA gate has blocked before/after verification for seven releases. Two small
scripts close that gap on development, with no policy exemption:

- **`platform/frontend/scripts/admin-enroll.mjs`** logs in with a password, calls
  `/auth/mfa/enroll` on the restricted session (the gate allows enrollment),
  computes the TOTP code, confirms it, then proves a TOTP login works. It writes
  `{ base_url, username, password, totp_secret }` to a file the operator chooses,
  outside the repository.
- **`platform/frontend/scripts/admin-capture.mjs`** logs in with a computed code (retrying across a
  TOTP step boundary, because the server refuses a replayed step), injects the
  tokens, acknowledges the privacy dialog for the automation account, then opens
  each System sub-tab, waits for a panel-specific selector, and screenshots it.
  It exits non-zero on a missing panel, a page error, or no capture at all.

Markers are element selectors, not words: an earlier text-based version passed
on the header while the panel body had not rendered, and failed when the same
words appeared in a hidden view.

## Verification

- **Before:** baseline captured against 5.65.47 on development — 7 of 7 sub-tabs,
  no page errors, screenshots stored outside the repository.
- **After:** the same capture against this release's development build. Every
  sub-tab renders, with the same panel present and no page errors.
- Five component tests: the default health panel, one panel per sub-tab, the
  gates hiding the tester and stress tabs, `notify` forwarding, and the selected
  sub-tab surviving a remount.
- 232 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (8 strings moved).
- Production build and the bundle budget pass.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.

The capture identity is a development-only account (`dummyadmin`) with a stored
TOTP seed. The seed lives outside the repository; the account has no role in
production, and production's administrators are untouched.
