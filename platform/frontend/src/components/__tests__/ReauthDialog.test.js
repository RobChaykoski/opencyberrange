import { flushPromises, mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import modalDialog from '../../directives/modalDialog'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))

const { post } = vi.hoisted(() => ({
  post: vi.fn().mockResolvedValue({ data: { reauth: true } }),
}))
vi.mock('../../api/axios', () => ({ default: { post } }))

import ReauthDialog from '../ReauthDialog.vue'

const mountDialog = () =>
  mount(ReauthDialog, {
    attachTo: document.body,
    global: { directives: { 'modal-dialog': modalDialog } },
  })

describe('ReauthDialog', () => {
  beforeEach(() => {
    post.mockClear()
    localStorage.clear()
  })

  it('opens on the reauth event and submits the password', async () => {
    localStorage.setItem('user', JSON.stringify({ mfa_enabled: false }))
    const wrapper = mountDialog()
    window.dispatchEvent(
      new CustomEvent('ocr:reauth-required', { detail: { purpose: 'account export' } })
    )
    await flushPromises()
    expect(wrapper.text()).toContain('account export')

    const inputs = wrapper.findAll('input')
    expect(inputs.length).toBeGreaterThan(0)
    await inputs[0].setValue('correct horse battery staple')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/auth/reauth', {
      password: 'correct horse battery staple', // security-delta: allow credential-like assignment
      totp_code: null,
    })
    wrapper.unmount()
  })

  it('focuses the password field, traps Tab, closes on Escape, and restores focus', async () => {
    localStorage.setItem('user', JSON.stringify({ mfa_enabled: false }))
    const trigger = document.createElement('button')
    document.body.appendChild(trigger)
    trigger.focus()
    const wrapper = mountDialog()

    window.dispatchEvent(
      new CustomEvent('ocr:reauth-required', { detail: { purpose: 'account export' } })
    )
    await nextTick()
    await nextFrame()

    const dialog = wrapper.get('[role="dialog"]')
    const password = wrapper.get('input[type="password"]').element
    const close = wrapper.get('.reauth-close').element
    const submit = wrapper.get('button[type="submit"]').element
    expect(document.activeElement).toBe(password)

    submit.focus()
    await dialog.trigger('keydown', { key: 'Tab' })
    expect(document.activeElement).toBe(close)

    close.focus()
    await dialog.trigger('keydown', { key: 'Tab', shiftKey: true })
    expect(document.activeElement).toBe(submit)

    await dialog.trigger('keydown', { key: 'Escape' })
    await nextTick()
    expect(wrapper.find('[role="dialog"]').exists()).toBe(false)
    expect(document.activeElement).toBe(trigger)

    wrapper.unmount()
    trigger.remove()
  })
})
