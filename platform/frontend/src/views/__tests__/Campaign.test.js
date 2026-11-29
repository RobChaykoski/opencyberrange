import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post } = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }))

vi.mock('../../api/axios', () => ({ default: { get, post } }))

import Campaign from '../Campaign.vue'

const CAMPAIGN_ID = 'linux-exposure-to-response'

const campaign = {
  id: CAMPAIGN_ID,
  title: 'Linux Exposure to Response',
  version: '1.1.0',
  stages: [{ id: 'discover', title: 'Establish the Attack Surface' }],
  completion: { required_competencies: ['NET-031', 'LIN-005'] },
}

const instance = {
  id: 1,
  status: 'active',
  current_stage: 'discover',
  artifacts: [{ status: 'accepted', competency: 'NET-031' }],
}

const labs = [
  {
    slug: 'linux-1-1-ssh-service-detection',
    title: 'SSH Service Detection',
    stage: 'discover',
    stage_title: 'Establish the Attack Surface',
    allowed: true,
    missing: [],
  },
  {
    slug: 'linux-2-1-ssh-basic-login',
    title: 'SSH Basic Login',
    stage: 'discover',
    stage_title: 'Establish the Attack Surface',
    allowed: false,
    missing: ['needs accepted artifact: configuration_assessment'],
  },
]

const capacity = {
  total: 9,
  remaining: 8,
  wip: 1,
  wip_limit: 2,
  pending_refunds: 0,
  abandon_cooldown_hours: 24,
}

const board = {
  available: [
    {
      id: 'triage-exposed-services',
      title: 'Triage the exposed services',
      type: 'investigation',
      priority: 'high',
      effort: 1,
      stage: 'discover',
      required_competencies: ['NET-031'],
      required_artifacts: ['service_inventory'],
      outputs: ['service_inventory'],
      missing: [],
      accepting: true,
    },
    {
      id: 'validate-access-path',
      title: 'Validate the access path',
      type: 'investigation',
      priority: 'high',
      effort: 2,
      stage: 'assess',
      required_competencies: ['NET-033'],
      required_artifacts: ['authentication_result'],
      outputs: ['attack_path'],
      missing: ['competency NET-033'],
      accepting: false,
    },
  ],
  tickets: [
    {
      id: 9,
      ticket_key: 'triage-exposed-services',
      title: 'Triage the exposed services',
      type: 'investigation',
      effort: 1,
      status: 'accepted',
    },
  ],
}

function route() {
  get.mockReset()
  get.mockImplementation((url) => {
    if (url === '/campaigns') {
      return Promise.resolve({ data: { campaigns: [{ id: CAMPAIGN_ID }] } })
    }
    if (url === `/campaigns/${CAMPAIGN_ID}`) {
      return Promise.resolve({ data: { campaign, instance, labs } })
    }
    if (url === `/campaigns/${CAMPAIGN_ID}/capacity`) {
      return Promise.resolve({ data: capacity })
    }
    if (url === `/campaigns/${CAMPAIGN_ID}/tickets`) {
      return Promise.resolve({ data: board })
    }
    return Promise.reject(new Error(`unexpected ${url}`))
  })
}

describe('Campaign', () => {
  beforeEach(() => {
    post.mockReset()
    route()
  })

  it('shows capacity, reachable labs, and why a lab is locked', async () => {
    const wrapper = mount(Campaign)
    await flushPromises()

    expect(wrapper.text()).toContain('8 / 9')
    expect(wrapper.text()).toContain('1 / 2')
    expect(wrapper.text()).toContain('SSH Service Detection')
    expect(wrapper.text()).toContain('Reachable')
    expect(wrapper.text()).toContain('Locked')
    expect(wrapper.text()).toContain('needs accepted artifact: configuration_assessment')
  })

  it('renders blocked tickets with the missing condition and disables them', async () => {
    const wrapper = mount(Campaign)
    await flushPromises()

    expect(wrapper.text()).toContain('Needs competency NET-033')
    const disabled = wrapper
      .findAll('button')
      .filter((button) => button.text() === 'Not yet available')
    expect(disabled.length).toBe(1)
    expect(disabled[0].attributes('disabled')).toBeDefined()
  })

  it('accepts an available ticket and refreshes', async () => {
    post.mockResolvedValue({ data: {} })
    const wrapper = mount(Campaign)
    await flushPromises()

    const accept = wrapper
      .findAll('button')
      .find((button) => button.text() === 'Accept ticket')
    expect(accept).toBeTruthy()
    await accept.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith(
      `/campaigns/${CAMPAIGN_ID}/tickets/triage-exposed-services/accept`,
      {},
    )
  })

  it('offers completion only when every competency is demonstrated', async () => {
    const wrapper = mount(Campaign)
    await flushPromises()

    const complete = wrapper
      .findAll('button')
      .find((button) => button.text().includes('Complete'))
    expect(complete.text()).toContain('Complete when competencies are demonstrated')
    expect(complete.attributes('disabled')).toBeDefined()
  })
})
