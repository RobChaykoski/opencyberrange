import { mount, flushPromises } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post } = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }))

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
  },
}))

import RangeBox from '../RangeBox.vue'

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [{ path: '/:pathMatch(.*)*', component: { template: '<div />' } }],
  })
}

function stubBrowserApis() {
  if (!globalThis.ResizeObserver) {
    globalThis.ResizeObserver = class {
      observe() {}
      disconnect() {}
    }
  }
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
}

const stubRouterLink = { template: '<a><slot /></a>' }

describe('RangeBox connection delay', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    get.mockResolvedValue({ data: { transport: 'kasm' } })
    post.mockResolvedValue({ data: { ticket: 'ticket' } })
    stubBrowserApis()
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('connects immediately when the parent reports the desktop is ready', async () => {
    const wrapper = mount(RangeBox, {
      props: { standalone: true, ready: true },
      global: { plugins: [makeRouter()], stubs: { 'router-link': stubRouterLink } },
    })
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/rangebox/transport', { params: { standalone: true } })
    wrapper.unmount()
  })

  it('keeps the startup delay when readiness is not confirmed', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    const wrapper = mount(RangeBox, {
      props: { standalone: true },
      global: { plugins: [makeRouter()], stubs: { 'router-link': stubRouterLink } },
    })
    await flushPromises()

    expect(get).not.toHaveBeenCalled()
    await vi.advanceTimersByTimeAsync(1999)
    expect(get).not.toHaveBeenCalled()
    await vi.advanceTimersByTimeAsync(1)
    await flushPromises()
    expect(get).toHaveBeenCalledWith('/rangebox/transport', { params: { standalone: true } })
    wrapper.unmount()
  })
})
