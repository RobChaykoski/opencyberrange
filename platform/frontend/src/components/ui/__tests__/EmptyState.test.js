import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import EmptyState from '../EmptyState.vue'

describe('EmptyState', () => {
  it('renders the message slot', () => {
    const wrapper = mount(EmptyState, { slots: { default: 'No snapshots available.' } })
    expect(wrapper.text()).toContain('No snapshots available.')
  })

  it('applies the requested variant class', () => {
    const wrapper = mount(EmptyState, { props: { variant: 'error' } })
    expect(wrapper.classes()).toContain('empty-state')
    expect(wrapper.classes()).toContain('empty-state--error')
  })

  it('supports the list and page variants', () => {
    for (const variant of ['compact', 'tight', 'default', 'page', 'large', 'inline', 'error', 'card', 'card-page']) {
      const wrapper = mount(EmptyState, { props: { variant } })
      expect(wrapper.classes()).toContain(`empty-state--${variant}`)
    }
  })

  it('adds the stacked layout only when asked', () => {
    const inline = mount(EmptyState)
    expect(inline.classes()).not.toContain('empty-state--stacked')

    const stacked = mount(EmptyState, { props: { layout: 'stacked' } })
    expect(stacked.classes()).toContain('empty-state--stacked')
  })

  it('only adds paragraph spacing when asked', () => {
    expect(mount(EmptyState).classes()).not.toContain('empty-state--spaced')
    const spaced = mount(EmptyState, { props: { spaceParagraphs: true } })
    expect(spaced.classes()).toContain('empty-state--spaced')
  })

  it('renders title and hint slots around the icon', () => {
    const wrapper = mount(EmptyState, {
      props: { variant: 'card' },
      slots: {
        icon: '<svg class="empty-state__icon" />',
        title: 'No wins yet.',
        hint: 'Capture a flag.',
      },
    })
    expect(wrapper.find('.empty-state__icon').exists()).toBe(true)
    expect(wrapper.find('.empty-state__title').text()).toBe('No wins yet.')
    expect(wrapper.find('.empty-state__hint').text()).toBe('Capture a flag.')
  })

  it('omits empty title and hint elements', () => {
    const wrapper = mount(EmptyState)
    expect(wrapper.find('.empty-state__title').exists()).toBe(false)
    expect(wrapper.find('.empty-state__hint').exists()).toBe(false)
  })

  it('can render as a paragraph for inline copy', () => {
    const wrapper = mount(EmptyState, { props: { as: 'p' } })
    expect(wrapper.element.tagName).toBe('P')
  })

  it('passes a role through for live error states', () => {
    const wrapper = mount(EmptyState, { props: { variant: 'error', role: 'alert' } })
    expect(wrapper.attributes('role')).toBe('alert')
  })

  it('omits an empty role and action wrapper', () => {
    const wrapper = mount(EmptyState)
    expect(wrapper.attributes('role')).toBeUndefined()
    expect(wrapper.find('.empty-state__actions').exists()).toBe(false)
  })

  it('renders the actions slot when the caller provides one', () => {
    const wrapper = mount(EmptyState, {
      slots: { default: 'Nothing yet', actions: '<button>Retry</button>' },
    })
    expect(wrapper.find('.empty-state__actions').exists()).toBe(true)
    expect(wrapper.find('.empty-state__actions button').text()).toBe('Retry')
  })
})
