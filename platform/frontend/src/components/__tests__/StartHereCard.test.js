import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import StartHereCard from '../StartHereCard.vue'

const stubs = {
  'router-link': { props: ['to'], template: '<a :href="to"><slot /></a>' },
}

describe('StartHereCard', () => {
  it('offers the three first-run paths and dismisses', async () => {
    const wrapper = mount(StartHereCard, {
      props: { visible: true, tourAvailable: true },
      global: { stubs },
    })
    expect(wrapper.text()).toContain('Your first 15 minutes on the range')
    expect(wrapper.text()).toContain('Choose what interests you')
    expect(wrapper.text()).toContain('Take the 60-second tour')
    expect(wrapper.text()).toContain('Browse the catalogue')
    expect(wrapper.find('a[href="/discover"]').exists()).toBe(true)
    expect(wrapper.find('a[href="/exercises"]').exists()).toBe(true)

    await wrapper.get('.start-here__dismiss').trigger('click')
    expect(wrapper.emitted('dismiss')).toHaveLength(1)

    await wrapper.findAll('.start-here__card')[1].trigger('click')
    expect(wrapper.emitted('tour')).toHaveLength(1)
  })

  it('omits the tour button when no tour handler is available', () => {
    const wrapper = mount(StartHereCard, {
      props: { visible: true, tourAvailable: false },
      global: { stubs },
    })
    expect(wrapper.text()).not.toContain('Take the 60-second tour')
    expect(wrapper.findAll('.start-here__card')).toHaveLength(2)
  })

  it('renders nothing when hidden', () => {
    const wrapper = mount(StartHereCard, {
      props: { visible: false, tourAvailable: true },
      global: { stubs },
    })
    expect(wrapper.find('.start-here').exists()).toBe(false)
  })
})
