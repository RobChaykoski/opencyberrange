# Release 5.65.22 deliverables

Date: 10 December 2026

A RangeBox polish patch.

## Connection feedback

- The "Connecting to RangeBox" overlay now also covers the KasmVNC transport.
  Kasm boots the slowest, and the viewport used to sit blank until its iframe
  fired `load`.
- The exhausted-reconnect state has an explicit **Reload page** button next to
  Reconnect, instead of telling a student to reload the page themselves.

## Session resilience

- Returning to the tab reconnects a disconnected session. The listener checks
  for `disconnected`, so it never resurrects an `expired` session.
- The mobile "open the desktop anyway" choice is remembered in
  `localStorage`, so it survives the next launch instead of needing the query
  string again.

## Lab dock

- The dock shows the first target address next to the lab name.
- Flag entry (input, Paste, Submit) is disabled while the desktop is not
  connected, so a flag cannot be submitted into a dead session. Copying a
  target address stays available.

## Not in this release

The noVNC `scaleViewport` + `resizeSession` simplification is deferred: it
changes how the remote resolution is negotiated and needs a live noVNC session
to verify the cursor mapping and reflow. It will ship separately with that
check.

## Verification

- Frontend: 136 passed; the production build succeeds.
- Signed supply-chain lock covers 915 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.
- The RangeBox page was part of the 5.65.21 axe pass at 375/768/1280 and had no
  violations.

## Deployment

No migration. Alembic stays at `0081_webauthn`. Both images are rebuilt for the
version bump; no lab images change.
