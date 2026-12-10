import { mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import Toast, { clearToasts, showToast } from '../Toast.vue'

describe('Toast', () => {
  beforeEach(() => {
    clearToasts()
    vi.useFakeTimers()
  })

  afterEach(() => {
    clearToasts()
    vi.useRealTimers()
  })

  it('shows a message and auto-dismisses it', async () => {
    const wrapper = mount(Toast)
    showToast('Saved')
    await wrapper.vm.$nextTick()
    expect(wrapper.text()).toContain('Saved')

    vi.advanceTimersByTime(4000)
    await wrapper.vm.$nextTick()
    expect(wrapper.find('.toast').exists()).toBe(false)
  })

  it('queues a second message instead of overwriting the first', async () => {
    const wrapper = mount(Toast)
    showToast('First')
    await wrapper.vm.$nextTick()
    showToast('Second')
    await wrapper.vm.$nextTick()
    expect(wrapper.text()).toContain('First')
    expect(wrapper.text()).not.toContain('Second')

    await wrapper.find('.toast__close').trigger('click')
    await wrapper.vm.$nextTick()
    expect(wrapper.text()).toContain('Second')
  })

  it('keeps an error until it is dismissed', async () => {
    const wrapper = mount(Toast)
    showToast('Upload failed', 'error')
    await wrapper.vm.$nextTick()
    expect(wrapper.find('.toast').attributes('role')).toBe('alert')

    vi.advanceTimersByTime(60000)
    await wrapper.vm.$nextTick()
    expect(wrapper.text()).toContain('Upload failed')

    await wrapper.find('.toast__close').trigger('click')
    await wrapper.vm.$nextTick()
    expect(wrapper.find('.toast').exists()).toBe(false)
  })
})
