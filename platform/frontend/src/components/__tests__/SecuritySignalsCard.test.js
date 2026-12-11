import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'

import SecuritySignalsCard from '../SecuritySignalsCard.vue'

const payload = {
  generated_at: '2026-12-11T00:00:00Z',
  mfa: { window_hours: 24, sign_ins: 40, failed: 3, failed_per_1000: 75 },
  revocation: { samples: 1200, p50_ms: 2.4, p95_ms: 7.1, max_ms: 40, unavailable: 0 },
  wiki_auth: { window_minutes: 15, subrequests: 30, per_minute: 2 },
  pool: { saturated_since_start: 0 },
}

const get = vi.fn().mockResolvedValue({ data: payload })
vi.mock('../../api/axios', () => ({
  default: { get: (...args) => get(...args) },
}))

describe('SecuritySignalsCard', () => {
  it('shows the four signals with their windows', async () => {
    const wrapper = mount(SecuritySignalsCard)
    await vi.waitFor(() => expect(wrapper.text()).toContain('Failed MFA per 1,000'))

    expect(wrapper.text()).toContain('75')
    expect(wrapper.text()).toContain('3 failed of 40 sign-ins')
    expect(wrapper.text()).toContain('7.1 ms')
    expect(wrapper.text()).toContain('p50 2.4 ms over 1200 checks')
    expect(wrapper.text()).toContain('2/min')
    expect(wrapper.text()).toContain('last 15 min')
    expect(wrapper.text()).toContain('Since the backend started')
  })

  it('warns when a signal crosses its threshold', async () => {
    const wrapper = mount(SecuritySignalsCard)
    await vi.waitFor(() => expect(wrapper.text()).toContain('Failed MFA per 1,000'))

    const warn = wrapper.findAll('.signal__value--warn')
    expect(warn).toHaveLength(1) // only the MFA rate is over the line
  })

  it('reports an unreadable response instead of showing stale numbers', async () => {
    get.mockRejectedValueOnce({ response: { data: { detail: 'Not allowed' } } })
    const wrapper = mount(SecuritySignalsCard)
    await vi.waitFor(() => expect(wrapper.text()).toContain('Not allowed'))

    expect(wrapper.find('.signals__grid').exists()).toBe(false)
  })
})
