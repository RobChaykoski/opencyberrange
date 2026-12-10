# Release 5.65.32 deliverables

Date: 10 December 2026

A navigation-latency patch. Every view is a lazily imported chunk, so the first
visit to a heavy view waits for that chunk after the click. The intent to
navigate is visible before the click, so the download now starts then.

## Route prefetch on intent

`src/utils/routePrefetch.js` and its install in `main.js`:

- one delegated listener set on the document for `mouseover`, `focusin`, and
  `touchstart`, so nothing has to be added to individual links or views;
- the link's href is resolved through the router; the leaf record's lazy loader
  is invoked, which is exactly what the router would do on navigation, so the
  module is warm and the chunk request is a no-op later;
- one import per route per session; a rejected import is forgotten so the
  chunk-reload recovery can retry rather than the route being marked warm
  forever;
- nothing for a new tab, a `download`, an `external` rel, a cross-origin href, a
  same-page `#` link, `save-data`, or a `2g`/`slow-2g` connection.

Prefetching a role-gated view's chunk is harmless: the chunk is public build
output, and the navigation guard still decides whether the view renders.

## Verification

- 154 frontend tests pass (13 new: loader resolution, once-per-route, retry
  after a rejected import, synchronous throw, connection guard, delegation,
  ignored link shapes, listener teardown).
- Production build succeeds; eslint has no errors; the UI-string baseline is
  unchanged.
- Signed supply-chain lock covers 922 files and 223 lab hashes.
- Live browser check on the development host after deploy (see the deployment
  statement).

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images
change.
