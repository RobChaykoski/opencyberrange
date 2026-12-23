import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import modalDialog from '../../directives/modalDialog'

const { push } = vi.hoisted(() => ({ push: vi.fn() }))
vi.mock('vue-router', () => ({ useRouter: () => ({ push }) }))

import CommandPalette from '../CommandPalette.vue'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))

const mountPalette = () =>
  mount(CommandPalette, {
    attachTo: document.body,
    global: { directives: { 'modal-dialog': modalDialog } },
  })

async function openPalette(wrapper) {
  window.dispatchEvent(new CustomEvent('ocr:command-palette'))
  await nextTick()
  await nextFrame()
  return wrapper.get('#cmdk-input').element
}

describe('CommandPalette', () => {
  beforeEach(() => {
    push.mockClear()
    localStorage.clear()
  })

  it('focuses search on open, closes on Escape, and restores focus', async () => {
    const trigger = document.createElement('button')
    document.body.appendChild(trigger)
    trigger.focus()
    const wrapper = mountPalette()

    const input = await openPalette(wrapper)
    expect(document.activeElement).toBe(input)

    await wrapper.get('.cmdk').trigger('keydown', { key: 'Tab' })
    expect(document.activeElement).toBe(input)

    await wrapper.get('.cmdk').trigger('keydown', { key: 'Escape' })
    await nextTick()
    expect(wrapper.find('.cmdk').exists()).toBe(false)
    expect(document.activeElement).toBe(trigger)

    wrapper.unmount()
    trigger.remove()
  })

  it('filters by role and opens the highlighted page', async () => {
    localStorage.setItem('user', JSON.stringify({ role: 'student' }))
    const wrapper = mountPalette()
    await openPalette(wrapper)

    await wrapper.get('#cmdk-input').setValue('admin')
    expect(wrapper.find('.cmdk__empty').exists()).toBe(true)

    await wrapper.get('#cmdk-input').setValue('profile')
    await wrapper.get('#cmdk-input').trigger('keydown', { key: 'Enter' })
    expect(push).toHaveBeenCalledWith('/profile')
    expect(wrapper.find('.cmdk').exists()).toBe(false)
    expect(document.activeElement).toBe(document.body)
    wrapper.unmount()
  })

  it('toggles with Ctrl+K and restores focus on close', async () => {
    const wrapper = mountPalette()
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }))
    await nextTick()
    await nextFrame()
    const input = wrapper.get('#cmdk-input').element
    expect(document.activeElement).toBe(input)

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }))
    await nextTick()
    expect(wrapper.find('.cmdk').exists()).toBe(false)
    expect(document.activeElement).toBe(document.body)
    wrapper.unmount()
  })
})
