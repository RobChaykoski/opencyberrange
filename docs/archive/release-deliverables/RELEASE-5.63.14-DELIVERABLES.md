# Release 5.63.14 deliverables

Date: 2026-11-30

A frontend resilience patch for tabs that stay open across a deployment.

## The failure

A learner logged in after the `5.63.13` deploy and reached the **Discover your
Cyber DNA** first-run page, but every action failed with a 404. The page is not
authorisation-gated: the tab was still running the previous entry bundle.

Vite names each lazy route chunk with a content hash. A deploy replaces the
frontend image, so the previous chunk names disappear. In this case:

| File requested by the old tab | Result | Current file |
|---|---|---|
| `/assets/TrackDetail-B1ryCQHs.js` | `404` | `TrackDetail-DtxvHIOx.js` |
| `/assets/DashboardRouter-BVSXd6-X.js` | `404` | `DashboardRouter-DIMenZb5.js` |

The `Discover` chunk hash happened to be unchanged, so the page rendered. Its
buttons lead to routes whose chunks had changed, so every click appeared broken.
A hard refresh loaded `index-tFLMh7fi.js` and the dashboard worked.

## The fix

`platform/frontend/src/utils/chunkReload.js` installs two recovery paths:

- the Vite `vite:preloadError` event for a failed module preload; and
- `router.onError()` for `Failed to fetch dynamically imported module` and the
  other dynamic-import failure messages.

Either path reloads the page once so the browser fetches the current
`index.html` and the matching chunk names. A `sessionStorage` timestamp blocks a
second reload for 60 seconds, so a genuinely broken deploy cannot trap the
browser in a refresh loop. The handler is installed from `main.js` before the
app mounts.

## Verification

- `src/utils/__tests__/chunkReload.test.js` covers error recognition, the reload
  cooldown, blocked storage, the Vite event, and the router path.
- Frontend suite: **123/123 tests pass**; ESLint clean.
- Production build succeeds; entry `index-BYThjVtD.js` is 101 KB and the bundle
  budget passes (600 KB per chunk, 200 KB entry).
- The live deployment was checked before the fix: all 20 assets referenced by
  the current `index.html` return `200`, so fresh loads were never affected.
- No database migration; Alembic head remains `0080_beginning_level_names`.

## Deployment note

This fix protects deploys from `5.63.14` onward. The `5.63.14` deploy itself
still replaces the `5.63.13` chunks, so anyone holding a `5.63.13` tab open must
refresh once. After that, a deploy recovers open tabs automatically.
