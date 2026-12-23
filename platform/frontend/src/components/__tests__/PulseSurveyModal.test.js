import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import modalDialog from '../../directives/modalDialog'

const { get, post } = vi.hoisted(() => ({
  get: vi.fn().mockResolvedValue({ data: { survey_opt_in: true } }),
  post: vi.fn().mockResolvedValue({ data: {} }),
}))
vi.mock('../../api/axios', () => ({ default: { get, post } }))

import PulseSurveyModal from '../PulseSurveyModal.vue'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))

const mountModal = () =>
  mount(PulseSurveyModal, {
    props: { show: false, labId: 7, labName: 'Log detective' },
    attachTo: document.body,
    global: {
      stubs: { teleport: true },
      directives: { 'modal-dialog': modalDialog },
    },
  })

describe('PulseSurveyModal', () => {
  beforeEach(() => {
    get.mockClear()
    post.mockClear()
  })

  it('moves focus into the modal, traps Tab, closes on Escape, and restores focus', async () => {
    const trigger = document.createElement('button')
    document.body.appendChild(trigger)
    trigger.focus()
    const wrapper = mountModal()

    await wrapper.setProps({ show: true })
    await nextTick()
    await nextFrame()

    const dialog = wrapper.get('[role="dialog"]')
    const close = wrapper.get('.pulse-modal__close').element
    expect(document.activeElement).toBe(close)

    const skip = dialog.get('footer button.btn--secondary').element
    skip.focus()
    await dialog.trigger('keydown', { key: 'Tab' })
    expect(document.activeElement).toBe(close)

    await dialog.trigger('keydown', { key: 'Escape' })
    await nextTick()
    expect(wrapper.emitted('done')).toEqual([[false]])

    await wrapper.setProps({ show: false })
    await nextTick()
    expect(document.activeElement).toBe(trigger)

    wrapper.unmount()
    trigger.remove()
  })
})
