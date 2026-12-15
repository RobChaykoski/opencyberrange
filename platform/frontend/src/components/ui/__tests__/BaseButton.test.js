import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import BaseButton from '../BaseButton.vue'

describe('BaseButton', () => {
  it('renders a non-submitting button by default', () => {
    const wrapper = mount(BaseButton)
    expect(wrapper.element.tagName).toBe('BUTTON')
    expect(wrapper.attributes('type')).toBe('button')
  })

  it('keeps an explicit type when the caller needs a submit button', () => {
    const wrapper = mount(BaseButton, { props: { type: 'submit' } })
    expect(wrapper.attributes('type')).toBe('submit')
  })

  it('maps variant, size and block onto the global button classes', () => {
    const wrapper = mount(BaseButton, {
      props: { variant: 'primary', size: 'sm', block: true },
    })
    expect(wrapper.classes()).toContain('btn')
    expect(wrapper.classes()).toContain('btn--primary')
    expect(wrapper.classes()).toContain('btn--sm')
    expect(wrapper.classes()).toContain('btn--block')
  })

  it('disables and announces a busy state while loading', () => {
    const wrapper = mount(BaseButton, { props: { loading: true } })
    expect(wrapper.attributes('disabled')).toBeDefined()
    expect(wrapper.attributes('aria-busy')).toBe('true')
  })

  it('omits aria-busy and disabled when idle', () => {
    const wrapper = mount(BaseButton)
    expect(wrapper.attributes('aria-busy')).toBeUndefined()
    expect(wrapper.attributes('disabled')).toBeUndefined()
  })

  it('forwards clicks and an accessible label', async () => {
    const wrapper = mount(BaseButton, { props: { ariaLabel: 'Verify now' } })
    expect(wrapper.attributes('aria-label')).toBe('Verify now')
    await wrapper.trigger('click')
    expect(wrapper.emitted('click')).toHaveLength(1)
  })

  it('exposes focus so a caller can move focus to it', () => {
    const wrapper = mount(BaseButton, { attachTo: document.body })
    expect(typeof wrapper.vm.focus).toBe('function')
    wrapper.vm.focus()
    expect(document.activeElement).toBe(wrapper.element)
    wrapper.unmount()
  })
})
