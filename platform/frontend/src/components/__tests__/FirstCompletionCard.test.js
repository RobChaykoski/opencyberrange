import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import FirstCompletionCard from '../FirstCompletionCard.vue'

const stubs = {
  'router-link': { props: ['to'], template: '<a :href="to"><slot /></a>' },
}

describe('FirstCompletionCard', () => {
  it('points to the evidence record and Cyber DNA and dismisses', async () => {
    const wrapper = mount(FirstCompletionCard, {
      props: { visible: true },
      global: { stubs },
    })
    expect(wrapper.text()).toContain('You finished your first exercise')
    expect(wrapper.find('a[href="/my-evidence"]').exists()).toBe(true)
    expect(wrapper.find('a[href="/profile?tab=skill-tree"]').exists()).toBe(true)

    await wrapper.get('.first-win__dismiss').trigger('click')
    expect(wrapper.emitted('dismiss')).toHaveLength(1)
  })

  it('offers the next exercise when one is available', () => {
    const wrapper = mount(FirstCompletionCard, {
      props: {
        visible: true,
        nextLink: '/exercises/linux?labId=2',
        nextLabel: 'Start your next exercise',
      },
      global: { stubs },
    })
    expect(wrapper.text()).toContain('Start your next exercise')
    expect(wrapper.find('a[href="/exercises/linux?labId=2"]').exists()).toBe(true)
    expect(wrapper.find('a[href="/my-evidence"]').classes()).toContain('btn--secondary')
  })

  it('renders nothing when hidden', () => {
    const wrapper = mount(FirstCompletionCard, {
      props: { visible: false },
      global: { stubs },
    })
    expect(wrapper.find('.first-win').exists()).toBe(false)
  })
})
