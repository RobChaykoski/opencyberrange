// Warm a lazy route's chunk before the click.
//
// Every view is a dynamic import, so the first visit to a heavy view waits for
// the chunk to download. The intent is visible a few hundred milliseconds early:
// the pointer moves onto the link, or keyboard focus lands on it. Start the
// import then, and the route is usually ready by the time the click happens.
//
// Deliberately conservative: one import per route per session, nothing on
// save-data or a 2G connection, nothing for a new tab, a download, or an
// external origin.

const WARMED = new Set()

// The leaf record of the resolved route, when its component is still a loader.
export function routeLoader(router, to) {
  const resolved = router?.resolve?.(to)
  if (!resolved || !resolved.matched?.length) return null
  const record = resolved.matched[resolved.matched.length - 1]
  const component = record?.components?.default
  if (typeof component !== 'function') return null
  return { key: record.path, load: component }
}

export function prefetchRoute(router, to, { warmed = WARMED } = {}) {
  const target = routeLoader(router, to)
  if (!target || warmed.has(target.key)) return false
  warmed.add(target.key)
  try {
    // A rejected import stays retryable: a chunk that 404s after a deploy is
    // exactly the case the reload recovery handles, and it must not be cached
    // as "already warmed".
    Promise.resolve(target.load()).catch(() => warmed.delete(target.key))
  } catch {
    warmed.delete(target.key)
    return false
  }
  return true
}

export function connectionAllowsPrefetch(connection) {
  if (!connection) return true
  if (connection.saveData) return false
  const type = String(connection.effectiveType || '')
  return type !== 'slow-2g' && type !== '2g'
}

function intentLink(event) {
  return event?.target?.closest?.('a[href]') || null
}

function isPrefetchable(link, location) {
  if (!link) return null
  if (link.target && link.target !== '_self') return null
  if (link.hasAttribute('download')) return null
  if ((link.getAttribute('rel') || '').includes('external')) return null
  let url
  try {
    url = new URL(link.getAttribute('href'), location?.href)
  } catch {
    return null
  }
  if (location?.origin && url.origin !== location.origin) return null
  if (url.pathname === location?.pathname && url.search === location?.search) return null
  return url.pathname + url.search
}

export function installRoutePrefetch(
  router,
  {
    target = globalThis.document,
    navigation = globalThis.navigator,
    location = globalThis.location,
    prefetch = (to) => prefetchRoute(router, to),
  } = {},
) {
  if (!router || !target?.addEventListener) return () => {}

  const onIntent = (event) => {
    if (!connectionAllowsPrefetch(navigation?.connection)) return
    const to = isPrefetchable(intentLink(event), location)
    if (!to) return
    prefetch(to)
  }

  const events = ['mouseover', 'focusin', 'touchstart']
  for (const name of events) {
    target.addEventListener(name, onIntent, { passive: true })
  }
  return () => {
    for (const name of events) target.removeEventListener(name, onIntent)
  }
}
