import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { afterEach, describe, expect, it } from 'vitest'

import ConfirmHost from '../../components/ConfirmHost.vue'
import modalDialog from '../../directives/modalDialog'
import { cancelDialog, confirmAction, dialogState, promptAction } from '../useConfirm'

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve))

const mountHost = () =>
  mount(ConfirmHost, {
    attachTo: document.body,
    global: {
      stubs: { teleport: true },
      directives: { 'modal-dialog': modalDialog },
    },
  })

afterEach(() => {
  if (dialogState.open) cancelDialog()
})

describe('useConfirm / ConfirmHost', () => {
  it('shows named danger confirmation and resolves true on approval', async () => {
    const wrapper = mountHost()
    const pending = confirmAction({
      title: 'Delete cohort',
      message: 'Delete cohort “Fall 2026” and its requirements?',
      confirmLabel: 'Delete cohort',
      danger: true,
    })
    await nextTick()
    await nextFrame()

    const dialog = wrapper.get('[role="dialog"]')
    expect(dialog.text()).toContain('Delete cohort')
    expect(dialog.text()).toContain('Fall 2026')
    expect(wrapper.find('button.btn--danger').exists()).toBe(true)

    await wrapper.findAll('button')[1].trigger('click')
    await expect(pending).resolves.toBe(true)
    await nextTick()
    expect(dialogState.open).toBe(false)
    wrapper.unmount()
  })

  it('resolves false when a confirmation is cancelled with Escape', async () => {
    const wrapper = mountHost()
    const pending = confirmAction('Continue with this action?')
    await nextTick()
    await nextFrame()

    await wrapper.get('[role="dialog"]').trigger('keydown', { key: 'Escape' })
    await expect(pending).resolves.toBe(false)
    wrapper.unmount()
  })

  it('validates and resolves a prompt value, or null when cancelled', async () => {
    const wrapper = mountHost()
    const pending = promptAction({
      title: 'Export reason required',
      message: 'Why is this report being exported?',
      textLabel: 'Reason for export',
      confirmLabel: 'Continue',
      minLength: 5,
    })
    await nextTick()
    await nextFrame()

    expect(wrapper.text()).toContain('Reason for export')
    expect(wrapper.findAll('button')[1].attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('  hi ')
    expect(wrapper.findAll('button')[1].attributes('disabled')).toBeDefined()

    await wrapper.get('input').setValue('  audit review  ')
    expect(wrapper.findAll('button')[1].attributes('disabled')).toBeUndefined()
    await wrapper.findAll('button')[1].trigger('click')
    await expect(pending).resolves.toBe('audit review')

    const cancelled = promptAction({ title: 'Cancel me', minLength: 0 })
    await nextTick()
    await wrapper.get('[role="dialog"]').trigger('keydown', { key: 'Escape' })
    await expect(cancelled).resolves.toBeNull()
    wrapper.unmount()
  })

  it('settles a superseded dialog instead of leaving it pending', async () => {
    const first = confirmAction('First question')
    const second = promptAction({ title: 'Second question', minLength: 0 })

    await expect(first).resolves.toBe(false)
    cancelDialog()
    await expect(second).resolves.toBeNull()
  })
})
