import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import RouteLoading from '../RouteLoading.vue'

describe('RouteLoading', () => {
  it('announces loading and keeps the visual skeleton hidden from assistive tech', () => {
    const wrapper = mount(RouteLoading)
    const status = wrapper.find('[role="status"]')
    expect(status.exists()).toBe(true)
    expect(status.attributes('aria-label')).toBe('Loading page')
    expect(wrapper.findAll('[aria-hidden="true"]').length).toBeGreaterThan(0)
  })
})
