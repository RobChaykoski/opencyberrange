import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import FailoverBanner from '../FailoverBanner.vue'
import InstanceStatusCard from '../InstanceStatusCard.vue'

function identity(overrides = {}) {
  return {
    available: true,
    node: 'prod',
    environment: 'production',
    role: 'primary',
    mode: 'primary',
    failover: false,
    promoted_at: null,
    promoted_from: null,
    expected_primary: null,
    note: null,
    source: 'file',
    release: '5.65.10',
    detail: 'prod is the primary instance for production.',
    ...overrides,
  }
}

describe('InstanceStatusCard', () => {
  it('is hidden when the backend has no identity', () => {
    const wrapper = mount(InstanceStatusCard, { props: { identity: null } })

    expect(wrapper.find('.instance-card').exists()).toBe(false)
  })

  it('renders the primary instance and its recorded source', () => {
    const wrapper = mount(InstanceStatusCard, {
      props: { identity: identity(), haAvailable: true },
    })

    expect(wrapper.text()).toContain('This instance')
    expect(wrapper.text()).toContain('prod')
    expect(wrapper.text()).toContain('Production')
    expect(wrapper.text()).toContain('Primary')
    expect(wrapper.text()).toContain('5.65.10')
    expect(wrapper.text()).toContain('Identity file')
    expect(wrapper.find('.instance-card--primary').exists()).toBe(true)
    expect(wrapper.text()).not.toContain('HA collector')
  })

  it('makes a failover instance unmistakable', () => {
    const wrapper = mount(InstanceStatusCard, {
      props: {
        identity: identity({
          node: 'dev',
          environment: 'production',
          mode: 'failover',
          failover: true,
          expected_primary: 'prod',
          promoted_at: '2026-12-06T18:45:00Z',
          detail: 'dev is serving as the failover instance in place of prod.',
        }),
        haAvailable: false,
      },
    })

    expect(wrapper.text()).toContain('Failover')
    expect(wrapper.text()).toContain('serving traffic in place of the primary')
    expect(wrapper.text()).toContain('2026-12-06T18:45:00Z')
    expect(wrapper.text()).toContain('HA collector has not written')
    expect(wrapper.find('.instance-card--failover').exists()).toBe(true)
  })

  it('explains an unrecorded identity without pretending it is healthy', () => {
    const wrapper = mount(InstanceStatusCard, {
      props: {
        identity: identity({
          node: null,
          source: 'default',
          mode: 'unknown',
          detail:
            'No deployment identity is recorded on this host. Set OCR_INSTANCE_NODE/ROLE or write /etc/identity.json.',
        }),
      },
    })

    expect(wrapper.text()).toContain('Not recorded')
    expect(wrapper.text()).toContain('no recorded deployment identity')
    expect(wrapper.find('.instance-card--unknown').exists()).toBe(true)
  })
})

describe('FailoverBanner', () => {
  const stubs = {
    'router-link': { template: '<a class="stub-link"><slot /></a>' },
  }

  it('stays hidden on a primary instance', () => {
    const wrapper = mount(FailoverBanner, {
      props: { identity: identity() },
      global: { stubs },
    })

    expect(wrapper.find('.failover-banner').exists()).toBe(false)
  })

  it('shows who this instance is standing in for', () => {
    const wrapper = mount(FailoverBanner, {
      props: {
        identity: identity({
          node: 'dev',
          mode: 'failover',
          failover: true,
          expected_primary: 'prod',
        }),
      },
      global: { stubs },
    })

    const text = wrapper.text()
    expect(text).toContain('Failover instance')
    expect(text).toContain('dev')
    expect(text).toContain('prod')
    expect(text).toContain('View instance status')
  })
})
