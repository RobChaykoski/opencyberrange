import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import AdminAttentionPanel from '../AdminAttentionPanel.vue'

describe('AdminAttentionPanel', () => {
  it('shows the counts and links each card to its tab', async () => {
    const wrapper = mount(AdminAttentionPanel, {
      props: {
        stats: { pending_users: 2, locked_users: 1, active_labs: 3 },
      },
    })

    expect(wrapper.text()).toContain('Pending approvals')
    expect(wrapper.text()).toContain('2')
    expect(wrapper.text()).toContain('Locked accounts')
    expect(wrapper.text()).toContain('Active labs')

    const cards = wrapper.findAll('button.attention__card')
    expect(cards.length).toBe(6)
    await cards[0].trigger('click')
    expect(wrapper.emitted('navigate')[0]).toEqual(['pending'])
  })

  it('does not alarm when nothing is waiting', () => {
    const wrapper = mount(AdminAttentionPanel, {
      props: { stats: { pending_users: 0, locked_users: 0, active_labs: 0 } },
    })
    expect(wrapper.findAll('.attention__card--alert').length).toBe(0)
    expect(wrapper.findAll('.attention__card--warn').length).toBe(0)
  })
})
