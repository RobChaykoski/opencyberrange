import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { describe, expect, it } from 'vitest'

import modalDialog from '../../directives/modalDialog'
import ConfirmDialog from '../ConfirmDialog.vue'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))

const openWith = (props = {}) =>
  mount(ConfirmDialog, {
    props: { open: true, title: 'Delete account', message: 'This cannot be undone.', ...props },
    attachTo: document.body,
    global: {
      stubs: { teleport: true },
      directives: { 'modal-dialog': modalDialog },
    },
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
    await wrapper.get('[role="dialog"]').trigger('keydown', { key: 'Escape' })
    expect(wrapper.emitted('cancel')).toHaveLength(1)

    const busy = openWith({ busy: true })
    await busy.get('[role="dialog"]').trigger('keydown', { key: 'Escape' })
    expect(busy.emitted('cancel')).toBeUndefined()

    wrapper.unmount()
    busy.unmount()
  })

  it('focuses the typed input, traps Tab, and restores focus on close', async () => {
    const trigger = document.createElement('button')
    document.body.appendChild(trigger)
    trigger.focus()

    const wrapper = openWith({ requireText: 'ada' })
    await nextTick()
    await nextFrame()

    const dialog = wrapper.get('[role="dialog"]')
    const input = wrapper.get('input').element
    const buttons = wrapper.findAll('button')
    expect(document.activeElement).toBe(input)

    await wrapper.get('input').setValue('ada')
    buttons[1].element.focus()
    await dialog.trigger('keydown', { key: 'Tab' })
    expect(document.activeElement).toBe(input)

    input.focus()
    await dialog.trigger('keydown', { key: 'Tab', shiftKey: true })
    expect(document.activeElement).toBe(buttons[1].element)

    await wrapper.setProps({ open: false })
    await nextTick()
    expect(document.activeElement).toBe(trigger)
    wrapper.unmount()
    trigger.remove()
  })

  it('focuses Cancel when no typed confirmation is required', async () => {
    const wrapper = openWith()
    await nextTick()
    await nextFrame()
    expect(document.activeElement).toBe(wrapper.findAll('button')[0].element)
    wrapper.unmount()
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

  it('collects a free-text prompt with minimum-length validation', async () => {
    const wrapper = openWith({
      prompt: true,
      textLabel: 'Reason for export',
      minLength: 5,
      helpText: 'At least 5 characters.',
      confirmLabel: 'Continue',
    })
    const confirm = () => wrapper.findAll('button')[1]

    expect(wrapper.text()).toContain('Reason for export')
    expect(wrapper.text()).toContain('At least 5 characters.')
    expect(confirm().attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('  no  ')
    expect(confirm().attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('  export for review  ')
    expect(confirm().attributes('disabled')).toBeUndefined()

    await confirm().trigger('click')
    expect(wrapper.emitted('confirm')).toEqual([['export for review']])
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
