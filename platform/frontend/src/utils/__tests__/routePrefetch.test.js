import { describe, expect, it, vi } from 'vitest'

import {
  connectionAllowsPrefetch,
  installRoutePrefetch,
  prefetchRoute,
  routeLoader,
} from '../routePrefetch'

function fakeRouter(loader, path = '/courses/:slug') {
  return {
    resolve: vi.fn((to) => {
      if (to === '/unknown') return { matched: [] }
      return { matched: [{ path, components: { default: loader } }] }
    }),
  }
}

function mouseOverLink(anchor) {
  document.body.appendChild(anchor)
  anchor.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }))
  return anchor
}

describe('routeLoader', () => {
  it('returns the leaf loader of a lazy route', () => {
    const loader = vi.fn()
    expect(routeLoader(fakeRouter(loader), '/courses/webpt').key).toBe('/courses/:slug')
  })

  it('ignores an unknown path', () => {
    expect(routeLoader(fakeRouter(vi.fn()), '/unknown')).toBeNull()
  })

  it('ignores a route whose component is already resolved', () => {
    const router = { resolve: () => ({ matched: [{ path: '/x', components: { default: {} } }] }) }
    expect(routeLoader(router, '/x')).toBeNull()
  })
})

describe('prefetchRoute', () => {
  it('loads a chunk once per route', async () => {
    const loader = vi.fn().mockResolvedValue({})
    const router = fakeRouter(loader)
    const warmed = new Set()
    expect(prefetchRoute(router, '/courses/webpt', { warmed })).toBe(true)
    expect(prefetchRoute(router, '/courses/netfor', { warmed })).toBe(false)
    expect(loader).toHaveBeenCalledTimes(1)
  })

  it('allows a retry after a failed import', async () => {
    const loader = vi.fn()
      .mockRejectedValueOnce(new Error('404'))
      .mockResolvedValueOnce({})
    const router = fakeRouter(loader)
    const warmed = new Set()
    prefetchRoute(router, '/courses/webpt', { warmed })
    await new Promise((resolve) => setTimeout(resolve, 0))
    expect(prefetchRoute(router, '/courses/webpt', { warmed })).toBe(true)
    expect(loader).toHaveBeenCalledTimes(2)
  })

  it('records a synchronous throw without marking the route warm', () => {
    const loader = vi.fn(() => { throw new Error('boom') })
    const router = fakeRouter(loader)
    const warmed = new Set()
    expect(prefetchRoute(router, '/courses/webpt', { warmed })).toBe(false)
    expect(prefetchRoute(router, '/courses/webpt', { warmed })).toBe(false)
    expect(loader).toHaveBeenCalledTimes(2)
  })
})

describe('connectionAllowsPrefetch', () => {
  it('stays quiet on save-data and 2G', () => {
    expect(connectionAllowsPrefetch({ saveData: true })).toBe(false)
    expect(connectionAllowsPrefetch({ effectiveType: '2g' })).toBe(false)
    expect(connectionAllowsPrefetch({ effectiveType: 'slow-2g' })).toBe(false)
  })

  it('allows a normal connection', () => {
    expect(connectionAllowsPrefetch(undefined)).toBe(true)
    expect(connectionAllowsPrefetch({ effectiveType: '4g' })).toBe(true)
  })
})

describe('installRoutePrefetch', () => {
  const options = (overrides = {}) => ({
    target: document,
    navigation: {},
    location: { href: 'http://localhost/dashboard', origin: 'http://localhost', pathname: '/dashboard', search: '' },
    ...overrides,
  })

  it('prefetches the route under the pointer', () => {
    const prefetch = vi.fn()
    const stop = installRoutePrefetch({ resolve: () => ({ matched: [] }) }, options({ prefetch }))
    const link = mouseOverLink(Object.assign(document.createElement('a'), { href: '/courses/webpt' }))
    expect(prefetch).toHaveBeenCalledWith('/courses/webpt')
    stop()
    link.remove()
  })

  it('prefetches on keyboard focus too', () => {
    const prefetch = vi.fn()
    const stop = installRoutePrefetch({ resolve: () => ({ matched: [] }) }, options({ prefetch }))
    const link = document.createElement('a')
    link.href = '/tracks/forensics'
    document.body.appendChild(link)
    link.dispatchEvent(new FocusEvent('focusin', { bubbles: true }))
    expect(prefetch).toHaveBeenCalledWith('/tracks/forensics')
    stop()
    link.remove()
  })

  it('ignores a new tab, an external origin, a download, and the current page', () => {
    const prefetch = vi.fn()
    const stop = installRoutePrefetch({ resolve: () => ({ matched: [] }) }, options({ prefetch }))
    const anchors = [
      Object.assign(document.createElement('a'), { href: '/courses/webpt', target: '_blank' }),
      Object.assign(document.createElement('a'), { href: 'https://example.com/courses' }),
      Object.assign(document.createElement('a'), { href: '/files/report.pdf', download: '' }),
      Object.assign(document.createElement('a'), { href: '/dashboard' }),
      Object.assign(document.createElement('a'), { href: '#section' }),
    ]
    for (const anchor of anchors) {
      mouseOverLink(anchor).dispatchEvent(new MouseEvent('mouseover', { bubbles: true }))
      anchor.remove()
    }
    expect(prefetch).not.toHaveBeenCalled()
    stop()
  })

  it('does nothing on a metered connection', () => {
    const prefetch = vi.fn()
    const stop = installRoutePrefetch(
      { resolve: () => ({ matched: [] }) },
      options({ prefetch, navigation: { connection: { saveData: true } } }),
    )
    const link = mouseOverLink(Object.assign(document.createElement('a'), { href: '/courses/webpt' }))
    expect(prefetch).not.toHaveBeenCalled()
    stop()
    link.remove()
  })

  it('detaches its listeners', () => {
    const prefetch = vi.fn()
    const stop = installRoutePrefetch({ resolve: () => ({ matched: [] }) }, options({ prefetch }))
    stop()
    const link = mouseOverLink(Object.assign(document.createElement('a'), { href: '/courses/webpt' }))
    expect(prefetch).not.toHaveBeenCalled()
    link.remove()
  })
})
