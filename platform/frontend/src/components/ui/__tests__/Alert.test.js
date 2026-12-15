import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import Alert from '../Alert.vue'

describe('Alert', () => {
  it('announces errors assertively', () => {
    const wrapper = mount(Alert, { slots: { default: 'Could not save.' } })
    expect(wrapper.attributes('role')).toBe('alert')
    expect(wrapper.classes()).toContain('alert--error')
    expect(wrapper.text()).toContain('Could not save.')
  })

  it('announces non-errors politely', () => {
    const wrapper = mount(Alert, {
      props: { variant: 'success' },
      slots: { default: 'Saved.' },
    })
    expect(wrapper.attributes('role')).toBe('status')
    expect(wrapper.classes()).toContain('alert--success')
  })

  it('has no close button unless dismissible', () => {
    const wrapper = mount(Alert)
    expect(wrapper.find('.alert__close').exists()).toBe(false)
  })

  it('exposes a labelled close control and emits dismiss', async () => {
    const wrapper = mount(Alert, { props: { dismissible: true } })
    const close = wrapper.find('.alert__close')
    expect(close.attributes('aria-label')).toBe('Dismiss')
    await close.trigger('click')
    expect(wrapper.emitted('dismiss')).toHaveLength(1)
  })
})
