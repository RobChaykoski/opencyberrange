import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import AdminUserTransferPanel from '../AdminUserTransferPanel.vue'

describe('AdminUserTransferPanel', () => {
  it('starts collapsed and expands to both directions', async () => {
    const wrapper = mount(AdminUserTransferPanel)
    expect(wrapper.text()).not.toContain('Export accounts')

    await wrapper.find('.expand-btn').trigger('click')
    expect(wrapper.text()).toContain('Export accounts')
    expect(wrapper.text()).toContain('Import accounts')
    expect(wrapper.text()).toContain('Reason for export')
  })
})
