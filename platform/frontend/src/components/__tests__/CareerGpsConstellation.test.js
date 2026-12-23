import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get } = vi.hoisted(() => ({ get: vi.fn() }))
vi.mock('../../api/axios', () => ({ default: { get } }))

import CareerGpsConstellation from '../CareerGpsConstellation.vue'

const GRAPH = {
  contract_version: '1.2',
  view: 'constellation',
  nodes: [
    {
      id: 'NET-001', name: 'Network Analysis', domain: 'NET', domain_label: 'Networking',
      score: 72, evidence: 3, held: true, territory: 'known',
      evidence_tier: 'operational', freshness: 'current', x: 20, y: 10, z: 5,
    },
    {
      id: 'TH-001', name: 'Threat Hunting', domain: 'TH', domain_label: 'Threat Hunting',
      score: 30, evidence: 1, held: false, territory: 'adjacent',
      evidence_tier: 'practical', freshness: 'aging', x: -30, y: 15, z: -8,
    },
    {
      id: 'AI-001', name: 'AI Concepts', domain: 'AI', domain_label: 'AI Security',
      score: null, evidence: 0, held: false, territory: 'unknown',
      evidence_tier: 'unseen', freshness: 'unmeasured', x: -50, y: -20, z: 12,
    },
  ],
  roles: [
    { id: 'soc-analyst', title: 'SOC Analyst', family: 'defender', flagship: true, required: ['NET-001', 'TH-001'], distance_percent: 42.5, overlap_percent: 57.5, x: -5, y: 12, z: 0 },
    { id: 'threat-hunter', title: 'Threat Hunter', family: 'defender', flagship: false, required: ['TH-001'], distance_percent: null, overlap_percent: null, x: -30, y: 15, z: -8 },
  ],
  edges: [
    { role_id: 'soc-analyst', competency_id: 'NET-001' },
    { role_id: 'soc-analyst', competency_id: 'TH-001' },
    { role_id: 'threat-hunter', competency_id: 'TH-001' },
  ],
  summary: { competencies: 3, with_evidence: 2, roles: 2, edges: 3, tiers: {} },
  legend: { territory: {}, tiers: {} },
  disclaimer: 'A navigation aid, not a prediction.',
}

function mountConstellation() {
  return mount(CareerGpsConstellation)
}

describe('CareerGpsConstellation', () => {
  beforeEach(() => {
    get.mockReset()
    window.matchMedia = vi.fn().mockReturnValue({ matches: false })
  })

  it('renders competency nodes, roles, edges, and the accessible list view', async () => {
    get.mockResolvedValue({ data: GRAPH })
    const wrapper = mountConstellation()
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/navigation/constellation')
    expect(wrapper.findAll('circle.constellation__node')).toHaveLength(3)
    expect(wrapper.findAll('line.constellation__edge')).toHaveLength(3)
    expect(wrapper.findAll('g.constellation__role')).toHaveLength(2)
    expect(wrapper.text()).toContain('SOC Analyst')
    expect(wrapper.text()).toContain('42.5% to destination')
    expect(wrapper.text()).toContain('not yet measured')
    expect(wrapper.text()).toContain('Network Analysis')
    expect(wrapper.text()).toContain('operational')
    expect(wrapper.text()).toContain('current (within 30 days)')
    expect(wrapper.find('details').text()).toContain('Accessible list view')

    expect(wrapper.find('[data-node-id="NET-001"]').attributes('data-territory')).toBe('known')
  })

  it('rotates and zooms from the keyboard without requiring a pointer', async () => {
    get.mockResolvedValue({ data: GRAPH })
    const wrapper = mountConstellation()
    await flushPromises()
    const viewport = wrapper.find('[role="application"]')
    const before = viewport.attributes('data-rotation')

    await viewport.trigger('keydown', { key: 'ArrowRight' })
    expect(viewport.attributes('data-rotation')).not.toBe(before)

    await viewport.trigger('keydown', { key: '+' })
    expect(Number(viewport.attributes('data-zoom'))).toBeGreaterThan(1)

    await viewport.trigger('keydown', { key: 'Home' })
    expect(viewport.attributes('data-zoom')).toBe('1.00')
  })

  it('disables auto-rotation when reduced motion is requested', async () => {
    window.matchMedia = vi.fn().mockReturnValue({ matches: true })
    get.mockResolvedValue({ data: GRAPH })
    const wrapper = mountConstellation()
    await flushPromises()
    const autoButton = wrapper.findAll('button')[0]
    expect(autoButton.attributes('disabled')).toBeDefined()
    await autoButton.trigger('click')
    expect(autoButton.attributes('aria-pressed')).toBe('false')
  })

  it('explains when Career GPS consent is off', async () => {
    get.mockRejectedValue({ response: { status: 403, data: { detail: 'Consent required' } } })
    const wrapper = mountConstellation()
    await flushPromises()
    expect(wrapper.text()).toContain('Career GPS consent is off')
    expect(wrapper.find('svg').exists()).toBe(false)
  })
})
