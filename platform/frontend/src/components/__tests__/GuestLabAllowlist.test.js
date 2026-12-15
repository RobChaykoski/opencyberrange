import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import GuestLabAllowlist from '../GuestLabAllowlist.vue'

const LABS = [
  { id: 1, name: 'Web Basics', slug: 'web-1-1-basics', category: 'web', is_active: true },
  { id: 2, name: 'Log Review', slug: 'beginning-cybersecurity-2-5-rangebox-log-review', category: 'general', is_active: true },
  { id: 3, name: 'Old Lab', slug: 'old-1-1-lab', category: 'general', is_active: false },
]

function mountPicker(overrides = {}) {
  return mount(GuestLabAllowlist, {
    props: {
      modelValue: '',
      labs: LABS,
      ...overrides,
    },
  })
}

describe('GuestLabAllowlist', () => {
  it('renders the labs with a selected count', () => {
    const wrapper = mountPicker({
      modelValue: 'web-1-1-basics, beginning-cybersecurity-2-5-rangebox-log-review',
    })
    expect(wrapper.text()).toContain('2 selected')
    expect(wrapper.text()).toContain('Web Basics')
    expect(wrapper.text()).toContain('web-1-1-basics')
    const checked = wrapper.findAll('input[type="checkbox"]').filter((el) => el.element.checked)
    expect(checked).toHaveLength(2)
  })

  it('filters by name, slug, or category', async () => {
    const wrapper = mountPicker()
    await wrapper.find('input[type="search"]').setValue('log-review')
    expect(wrapper.text()).toContain('Log Review')
    expect(wrapper.text()).not.toContain('Web Basics')
    await wrapper.find('input[type="search"]').setValue('nope')
    expect(wrapper.text()).toContain('No labs match this search.')
  })

  it('emits comma-separated slugs when toggling a lab', async () => {
    const wrapper = mountPicker({ modelValue: 'web-1-1-basics' })
    const logReview = wrapper
      .findAll('label.guest-allowlist__item')
      .find((label) => label.text().includes('Log Review'))
    await logReview.find('input[type="checkbox"]').setValue(true)
    const emitted = wrapper.emitted('update:modelValue')
    expect(emitted).toBeTruthy()
    expect(emitted.at(-1)).toEqual([
      'beginning-cybersecurity-2-5-rangebox-log-review, web-1-1-basics',
    ])
  })

  it('selects all shown and can clear the selection', async () => {
    const wrapper = mountPicker()
    await wrapper.find('input[type="search"]').setValue('web')
    const selectAll = wrapper.findAll('button').find((b) => b.text() === 'Select all shown')
    await selectAll.trigger('click')
    expect(wrapper.emitted('update:modelValue').at(-1)).toEqual(['web-1-1-basics'])

    const withSelection = mountPicker({ modelValue: 'web-1-1-basics' })
    const clear = withSelection.findAll('button').find((b) => b.text() === 'Clear')
    await clear.trigger('click')
    expect(withSelection.emitted('update:modelValue').at(-1)).toEqual([''])
  })
})
