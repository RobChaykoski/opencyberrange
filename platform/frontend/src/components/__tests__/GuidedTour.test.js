import { flushPromises, mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import modalDialog from '../../directives/modalDialog'

const { push } = vi.hoisted(() => ({ push: vi.fn().mockResolvedValue(undefined) }))
vi.mock('vue-router', () => ({
  useRouter: () => ({ push }),
  useRoute: () => ({ path: '/dashboard' }),
}))

import GuidedTour from '../GuidedTour.vue'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))
const steps = [
  { title: 'First step', body: 'Look here.' },
  { title: 'Second step', body: 'Then here.' },
]

const mountTour = () =>
  mount(GuidedTour, {
    props: { modelValue: false, steps },
    attachTo: document.body,
    global: { directives: { 'modal-dialog': modalDialog } },
  })

describe('GuidedTour', () => {
  beforeEach(() => {
    push.mockClear()
  })

  it('moves focus into the card, traps Tab, and restores focus on finish', async () => {
    const trigger = document.createElement('button')
    document.body.appendChild(trigger)
    trigger.focus()
    const wrapper = mountTour()

    await wrapper.setProps({ modelValue: true })
    await nextTick()
    await flushPromises()
    await nextTick()
    await nextFrame()

    const tour = wrapper.get('.gt')
    const skip = wrapper.get('.gt__skip').element
    const next = wrapper.get('.gt__btn--primary').element
    expect(document.activeElement).toBe(skip)

    next.focus()
    await tour.trigger('keydown', { key: 'Tab' })
    expect(document.activeElement).toBe(skip)

    skip.focus()
    await tour.trigger('keydown', { key: 'Tab', shiftKey: true })
    expect(document.activeElement).toBe(next)

    await tour.trigger('keydown', { key: 'Escape' })
    await nextTick()
    expect(wrapper.find('.gt').exists()).toBe(false)
    expect(wrapper.emitted('finish')).toEqual([[{ completed: false }]])
    expect(document.activeElement).toBe(trigger)

    wrapper.unmount()
    trigger.remove()
  })

  it('only advances through the dialog buttons, not global Enter', async () => {
    const wrapper = mountTour()
    await wrapper.setProps({ modelValue: true })
    await nextTick()
    await flushPromises()
    await nextTick()

    expect(wrapper.text()).toContain('Step 1 of 2')
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }))
    await nextTick()
    expect(wrapper.text()).toContain('Step 1 of 2')

    await wrapper.get('.gt__btn--primary').trigger('click')
    await nextTick()
    expect(wrapper.text()).toContain('Step 2 of 2')
    wrapper.unmount()
  })
})
