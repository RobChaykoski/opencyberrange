import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

// Only the interval timers are faked. Leaving setTimeout real keeps
// flushPromises() usable, which is how each await is settled.
const { get, post, del } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
  del: vi.fn(),
}))

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
    delete: (...args) => del(...args),
  },
}))

import RangeBoxHome from '../RangeBoxHome.vue'

const stubs = {
  'router-link': { template: '<a><slot /></a>' },
}

function wire({ queue }) {
  get.mockImplementation((url) => {
    if (url === '/rangebox/capacity') {
      return Promise.resolve({ data: { running: 0, max: 4, available: true, images: {} } })
    }
    if (url === '/rangebox/standalone/status') {
      return Promise.resolve({ data: { status: 'not_found' } })
    }
    if (url === '/rangebox/standalone/queue') {
      return Promise.resolve({ data: queue })
    }
    return Promise.resolve({ data: {} })
  })

  post.mockImplementation((url) => {
    if (String(url).startsWith('/rangebox/standalone/launch')) {
      // Capacity exhausted: the server answers 409 with the queue details, and
      // the page joins the line instead of showing an error.
      if (post.mock.calls.filter(([u]) => String(u).startsWith('/rangebox/standalone/launch')).length > 1) {
        return Promise.resolve({ data: { message: 'launching' } })
      }
      const error = new Error('queued')
      error.response = { status: 409, data: { detail: { queued: true } } }
      return Promise.reject(error)
    }
    if (url === '/rangebox/standalone/queue') {
      return Promise.resolve({
        data: { queued: true, position: 2, eta_seconds: 90, admitted: false },
      })
    }
    return Promise.resolve({ data: {} })
  })
}

const queuePolls = () => get.mock.calls.filter(([url]) => url === '/rangebox/standalone/queue').length
const launchPosts = () =>
  post.mock.calls.filter(([url]) => String(url).startsWith('/rangebox/standalone/launch')).length

async function joinTheLine() {
  const wrapper = mount(RangeBoxHome, { global: { stubs } })
  await flushPromises()
  await wrapper.find('.rangebox-card__actions button').trigger('click')
  await flushPromises()
  return wrapper
}

describe('RangeBoxHome queue polling', () => {
  beforeEach(() => {
    // jsdom has no matchMedia; useMobileView reads it during setup.
    if (!window.matchMedia) {
      window.matchMedia = (query) => ({
        matches: false,
        media: query,
        onchange: null,
        addEventListener: () => {},
        removeEventListener: () => {},
        addListener: () => {},
        removeListener: () => {},
        dispatchEvent: () => false,
      })
    }
    vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval'] })
    get.mockReset()
    post.mockReset()
    del.mockReset()
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('stops asking once the server says the entry is gone', async () => {
    wire({ queue: { queued: false, position: 0, eta_seconds: 0, admitted: false } })

    await joinTheLine()
    expect(queuePolls()).toBe(0)

    await vi.advanceTimersByTimeAsync(3000)
    await flushPromises()
    const afterFirstPoll = queuePolls()
    expect(afterFirstPoll).toBe(1)

    // The old defect: an interval outlived the queue and kept polling every
    // three seconds for the life of the tab while the page showed nothing.
    await vi.advanceTimersByTimeAsync(12000)
    await flushPromises()
    expect(queuePolls()).toBe(afterFirstPoll)
  })

  it('launches and stops polling once admitted', async () => {
    wire({ queue: { queued: true, position: 1, eta_seconds: 5, admitted: true } })

    await joinTheLine()
    expect(launchPosts()).toBe(1)

    await vi.advanceTimersByTimeAsync(3000)
    await flushPromises()
    expect(queuePolls()).toBe(1)
    expect(launchPosts()).toBe(2)

    await vi.advanceTimersByTimeAsync(12000)
    await flushPromises()
    expect(queuePolls()).toBe(1)
  })

  it('reports a dead end when the capacity retries are exhausted', async () => {
    get.mockImplementation((url) => {
      if (url === '/rangebox/capacity') {
        return Promise.resolve({ data: { running: 4, max: 4, available: true, images: {} } })
      }
      if (url === '/rangebox/standalone/status') {
        return Promise.resolve({ data: { status: 'not_found' } })
      }
      return Promise.resolve({ data: {} })
    })
    post.mockImplementation(() => {
      const error = new Error('full')
      error.response = {
        status: 503,
        data: { detail: { retry_after: 1, in_use: 4, max: 4 } },
      }
      return Promise.reject(error)
    })

    const wrapper = mount(RangeBoxHome, { global: { stubs } })
    await flushPromises()
    await wrapper.find('.rangebox-card__actions button').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('Trying again in')

    // Three retries, then a terminal message instead of a countdown that
    // simply vanishes.
    for (let attempt = 0; attempt < 4; attempt += 1) {
      await vi.advanceTimersByTimeAsync(1000)
      await flushPromises()
    }

    expect(wrapper.text()).toContain('still at capacity')
    expect(wrapper.find('.rangebox-card__actions button').text()).toBe('Launch RangeBox')
  })
})
