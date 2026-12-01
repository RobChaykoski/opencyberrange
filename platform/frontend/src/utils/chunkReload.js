// Recover a tab that was opened before a frontend deploy.
//
// Vite names every lazy route chunk with a content hash. A deploy replaces the
// whole dist tree, so a tab still running the previous entry bundle asks for a
// chunk that no longer exists and the route fails with a 404. That is what a
// learner sees as "every button is broken" after a release.
//
// The document itself is served with no-store, so a reload picks up the new
// entry bundle and the matching chunk names. Reload at most once per window so
// a genuinely broken deploy cannot trap the browser in a refresh loop.

export const CHUNK_RELOAD_KEY = 'ocr_stale_chunk_reload'
export const CHUNK_RELOAD_COOLDOWN_MS = 60_000

export function isChunkLoadError(error) {
  const message = String(error?.message || error || '')
  return (
    error?.name === 'ChunkLoadError'
    || /failed to fetch dynamically imported module/i.test(message)
    || /error loading dynamically imported module/i.test(message)
    || /importing a module script failed/i.test(message)
  )
}

export function reloadForStaleChunk({
  now = Date.now(),
  storage,
  reload,
} = {}) {
  let last = 0
  try {
    last = Number(storage?.getItem(CHUNK_RELOAD_KEY) || 0)
  } catch {
    // Private mode or blocked storage: still allow one reload.
  }
  if (last && now - last < CHUNK_RELOAD_COOLDOWN_MS) return false
  try {
    storage?.setItem(CHUNK_RELOAD_KEY, String(now))
  } catch {
    // The reload still fixes the tab; the guard is best effort.
  }
  reload?.()
  return true
}

export function installChunkReloadRecovery(
  router,
  {
    target = globalThis,
    now = () => Date.now(),
    storage = globalThis.sessionStorage,
    reload = () => globalThis.location.reload(),
  } = {},
) {
  const recover = () => reloadForStaleChunk({ now: now(), storage, reload })

  const onPreloadError = (event) => {
    event?.preventDefault?.()
    recover()
  }

  target.addEventListener('vite:preloadError', onPreloadError)
  router?.onError?.((error) => {
    if (isChunkLoadError(error)) recover()
  })

  return () => target.removeEventListener('vite:preloadError', onPreloadError)
}
