import { beforeEach, describe, expect, it, vi } from 'vitest'

import {
  CHUNK_RELOAD_COOLDOWN_MS,
  CHUNK_RELOAD_KEY,
  installChunkReloadRecovery,
  isChunkLoadError,
  reloadForStaleChunk,
} from '../chunkReload'

function memoryStorage(initial = {}) {
  const values = new Map(Object.entries(initial))
  return {
    getItem: (key) => (values.has(key) ? values.get(key) : null),
    setItem: (key, value) => values.set(key, String(value)),
    removeItem: (key) => values.delete(key),
  }
}

describe('stale chunk recovery', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('recognises the browser and Vite chunk-load failures', () => {
    expect(isChunkLoadError(new TypeError('Failed to fetch dynamically imported module: /assets/TrackDetail.js'))).toBe(true)
    expect(isChunkLoadError(new Error('error loading dynamically imported module'))).toBe(true)
    expect(isChunkLoadError(new Error('Importing a module script failed.'))).toBe(true)
    expect(isChunkLoadError(Object.assign(new Error('boom'), { name: 'ChunkLoadError' }))).toBe(true)
    expect(isChunkLoadError(new Error('Cannot read properties of undefined'))).toBe(false)
  })

  it('reloads once and then holds off during the cooldown', () => {
    const storage = memoryStorage()
    const reload = vi.fn()

    expect(reloadForStaleChunk({ now: 1_000, storage, reload })).toBe(true)
    expect(reload).toHaveBeenCalledTimes(1)
    expect(storage.getItem(CHUNK_RELOAD_KEY)).toBe('1000')

    expect(reloadForStaleChunk({ now: 1_000 + 10, storage, reload })).toBe(false)
    expect(reload).toHaveBeenCalledTimes(1)

    expect(
      reloadForStaleChunk({
        now: 1_000 + CHUNK_RELOAD_COOLDOWN_MS,
        storage,
        reload,
      }),
    ).toBe(true)
    expect(reload).toHaveBeenCalledTimes(2)
  })

  it('still reloads when storage is blocked', () => {
    const storage = {
      getItem: () => { throw new Error('blocked') },
      setItem: () => { throw new Error('blocked') },
    }
    const reload = vi.fn()

    expect(reloadForStaleChunk({ now: 1_000, storage, reload })).toBe(true)
    expect(reload).toHaveBeenCalledTimes(1)
  })

  it('recovers from a Vite preload error and a router chunk error', () => {
    const listeners = new Map()
    const target = {
      addEventListener: (type, handler) => listeners.set(type, handler),
      removeEventListener: (type) => listeners.delete(type),
    }
    let routerError
    const router = {
      onError: (handler) => { routerError = handler },
    }
    const reload = vi.fn()

    installChunkReloadRecovery(router, {
      target,
      now: () => 5_000,
      storage: memoryStorage(),
      reload,
    })

    const event = { preventDefault: vi.fn() }
    listeners.get('vite:preloadError')(event)
    expect(event.preventDefault).toHaveBeenCalledTimes(1)
    expect(reload).toHaveBeenCalledTimes(1)

    // A fresh window lets the router path be observed on its own.
    installChunkReloadRecovery(router, {
      target,
      now: () => 90_000,
      storage: memoryStorage(),
      reload,
    })
    routerError(new TypeError('Failed to fetch dynamically imported module: /assets/DashboardRouter.js'))
    expect(reload).toHaveBeenCalledTimes(2)

    routerError(new Error('Cannot read properties of undefined'))
    expect(reload).toHaveBeenCalledTimes(2)
  })
})
