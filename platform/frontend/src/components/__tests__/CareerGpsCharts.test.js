import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const get = vi.fn()
vi.mock('../../api/axios', () => ({ default: { get: (...args) => get(...args) } }))

import CareerGpsCharts from '../CareerGpsCharts.vue'

const EChartStub = {
  name: 'EChart',
  props: ['option', 'height', 'ariaLabel'],
  template: '<div class="echart-stub" />',
}

const POSITION = {
  position: {
    anchor_role: { role_id: 'soc-analyst', title: 'SOC Analyst' },
    evidence_total: 12,
    competencies_with_evidence: 4,
    held_count: 0,
    territory: { known: 1, adjacent: 2, unknown: 3 },
    held: [],
  },
  destinations: [
    {
      role_id: 'soc-analyst',
      title: 'SOC Analyst',
      overlap_percent: 50,
      distance: { percent: 50, label: 'estimated', confidence: 'moderate' },
    },
    {
      role_id: 'threat-hunter',
      title: 'Threat Hunter',
      overlap_percent: null,
      distance: { percent: null, label: 'unmeasured', confidence: 'unmeasured' },
    },
  ],
  disclaimer: 'A navigation aid, not a prediction.',
}

const ROUTE = {
  route: {
    role_id: 'soc-analyst',
    title: 'SOC Analyst',
    gap_count: 2,
    steps: [
      { order: 1, competency_id: 'NET-001', competency: 'Network Analysis', minutes: 90, labs: [{ slug: 'net-1-1', minutes: 90 }] },
      { order: 2, competency_id: 'TH-001', competency: 'Threat Hunting', minutes: 60, labs: [] },
    ],
    duration: { weeks: 2, weeks_min: 2, weeks_max: 3, weekly_hours: 3.5 },
  },
  pivot: {
    score: 42.5,
    retained_percent: 100,
    lost_percent: 0,
    banked: ['WIN-001'],
    note: 'Nothing is lost.',
    factors: {
      competency_similarity: { score: 50 },
      evidence_similarity: { score: 25 },
      experience_similarity: { score: null },
      path_synergy: { score: 75 },
    },
  },
}

function mockRoutes() {
  get.mockImplementation((url) => {
    if (url === '/navigation/position') return Promise.resolve({ data: POSITION })
    if (url.startsWith('/navigation/route/')) return Promise.resolve({ data: ROUTE })
    return Promise.reject(new Error(`unexpected url ${url}`))
  })
}

describe('CareerGpsCharts', () => {
  beforeEach(() => {
    get.mockReset()
  })

  it('renders position, route, and transfer charts from the navigation contract', async () => {
    mockRoutes()
    const wrapper = mount(CareerGpsCharts, {
      global: { stubs: { EChart: EChartStub } },
    })
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/navigation/position')
    expect(get).toHaveBeenCalledWith('/navigation/route/soc-analyst', { params: { time: 'medium' } })
    expect(wrapper.text()).toContain('12 evidence point(s)')
    expect(wrapper.text()).toContain('SOC Analyst')
    expect(wrapper.text()).toContain('2 week(s)')
    expect(wrapper.text()).toContain('42.5% carries over')
    expect(wrapper.text()).toContain('Banked and still counted: WIN-001')
    expect(wrapper.text()).toContain('not measured')

    const charts = wrapper.findAllComponents(EChartStub)
    expect(charts).toHaveLength(3)
    expect(charts[0].props('option').series[0].data.map((d) => d.value)).toEqual([1, 2, 3])
    expect(charts[1].props('option').series[0].data).toEqual([90, 60])
    expect(charts[2].props('option').series[0].data).toEqual([50, 25, null, 75])
  })

  it('refetches the route when the destination changes', async () => {
    mockRoutes()
    const wrapper = mount(CareerGpsCharts, {
      global: { stubs: { EChart: EChartStub } },
    })
    await flushPromises()
    get.mockClear()
    await wrapper.findAll('select')[0].setValue('threat-hunter')
    await flushPromises()
    expect(get).toHaveBeenCalledWith('/navigation/route/threat-hunter', { params: { time: 'medium' } })
  })

  it('keeps the 3D constellation opt-in and lazily loads it', async () => {
    mockRoutes()
    get.mockImplementation((url) => {
      if (url === '/navigation/position') return Promise.resolve({ data: POSITION })
      if (url.startsWith('/navigation/route/')) return Promise.resolve({ data: ROUTE })
      if (url === '/navigation/constellation') {
        return Promise.resolve({
          data: {
            view: 'constellation',
            nodes: [
              { id: 'NET-001', name: 'Network Analysis', domain: 'NET', territory: 'adjacent', held: false, score: 30, evidence: 1, evidence_tier: 'practical', freshness: 'current', x: 1, y: 2, z: 3 },
            ],
            roles: [
              { id: 'soc-analyst', title: 'SOC Analyst', distance_percent: 50, x: 1, y: 1, z: 1 },
            ],
            edges: [{ role_id: 'soc-analyst', competency_id: 'NET-001' }],
            summary: { competencies: 1, with_evidence: 1, roles: 1, edges: 1, tiers: {} },
            legend: { territory: {}, tiers: {} },
            disclaimer: 'A navigation aid, not a prediction.',
          },
        })
      }
      return Promise.reject(new Error(`unexpected url ${url}`))
    })
    const wrapper = mount(CareerGpsCharts, {
      global: { stubs: { EChart: EChartStub } },
    })
    await flushPromises()
    expect(get).not.toHaveBeenCalledWith('/navigation/constellation')

    const button = wrapper.find('button[aria-expanded]')
    expect(button.exists()).toBe(true)
    expect(button.attributes('aria-expanded')).toBe('false')
    await button.trigger('click')
    await vi.waitFor(() => {
      expect(get).toHaveBeenCalledWith('/navigation/constellation')
      expect(wrapper.text()).toContain('3D constellation (opt-in)')
    })
    expect(wrapper.find('button[aria-expanded]').attributes('aria-expanded')).toBe('true')
  })

  it('explains when Career GPS consent is off', async () => {
    get.mockRejectedValue({ response: { status: 403, data: { detail: 'Consent required' } } })
    const wrapper = mount(CareerGpsCharts, {
      global: { stubs: { EChart: EChartStub } },
    })
    await flushPromises()
    expect(wrapper.text()).toContain('Career GPS consent is off')
    expect(wrapper.findAllComponents(EChartStub)).toHaveLength(0)
  })
})
