import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import ConfirmDialog from '../ConfirmDialog.vue'

const openWith = (props = {}) =>
  mount(ConfirmDialog, {
    props: { open: true, title: 'Delete account', message: 'This cannot be undone.', ...props },
    attachTo: document.body,
    global: { stubs: { teleport: true } },
  })

describe('ConfirmDialog', () => {
  it('offers Cancel and Confirm, and announces itself as a modal', () => {
    const wrapper = openWith({ confirmLabel: 'Delete', danger: true })

    const dialog = wrapper.get('[role="dialog"]')
    expect(dialog.attributes('aria-modal')).toBe('true')
    expect(wrapper.text()).toContain('Delete account')
    expect(wrapper.text()).toContain('This cannot be undone.')
    expect(wrapper.find('button.btn--danger').exists()).toBe(true)

    wrapper.unmount()
  })

  it('emits cancel and confirm', async () => {
    const wrapper = openWith()
    const buttons = wrapper.findAll('button')

    await buttons[0].trigger('click')
    await buttons[1].trigger('click')

    expect(wrapper.emitted('cancel')).toHaveLength(1)
    expect(wrapper.emitted('confirm')).toHaveLength(1)
    wrapper.unmount()
  })

  it('closes on Escape unless it is busy', async () => {
    const wrapper = openWith()
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    await wrapper.vm.$nextTick()
    expect(wrapper.emitted('cancel')).toHaveLength(1)

    const busy = openWith({ busy: true })
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    await busy.vm.$nextTick()
    expect(busy.emitted('cancel')).toBeUndefined()

    wrapper.unmount()
    busy.unmount()
  })

  it('requires the typed value before it will confirm', async () => {
    const wrapper = openWith({ requireText: 'ada', textLabel: 'Type ada to confirm' })
    const confirm = () => wrapper.findAll('button')[1]

    expect(wrapper.text()).toContain('Type ada to confirm')
    expect(confirm().attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('ad')
    expect(confirm().attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('  ada  ')
    expect(confirm().attributes('disabled')).toBeUndefined()

    await confirm().trigger('click')
    expect(wrapper.emitted('confirm')).toHaveLength(1)
    wrapper.unmount()
  })

  it('does not ask for typed text when no value is required', () => {
    const wrapper = openWith()
    expect(wrapper.find('input').exists()).toBe(false)
    expect(wrapper.findAll('button')[1].attributes('disabled')).toBeUndefined()
    wrapper.unmount()
  })

  it('clears the typed value each time it opens', async () => {
    const wrapper = openWith({ requireText: 'ada' })
    await wrapper.get('input').setValue('ada')

    await wrapper.setProps({ open: false })
    await wrapper.setProps({ open: true })

    expect(wrapper.get('input').element.value).toBe('')
    expect(wrapper.findAll('button')[1].attributes('disabled')).toBeDefined()
    wrapper.unmount()
  })
})
