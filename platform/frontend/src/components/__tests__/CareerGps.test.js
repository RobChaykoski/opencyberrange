import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const post = vi.fn()
vi.mock('../../api/axios', () => ({ default: { post: (...args) => post(...args) } }))

import CareerGps from '../CareerGps.vue'

const GPS = {
  version: '2026.1',
  answers_received: false,
  answers_note: 'Answers are used for this view only.',
  questions: [
    {
      id: 'work',
      prompt: 'What kind of work draws you in?',
      options: [{ id: 'triage', label: 'Triage and response' }],
    },
  ],
  where_you_are: {
    top_domains: [
      {
        key: 'defensive',
        label: 'Defensive Operations',
        score: 80,
        evidence_count: 9,
        recent_count: 2,
        colour: 'green',
      },
    ],
    strongest_competencies: [
      { id: 'TH-001', name: 'Packet Analysis', domain: 'Defensive Operations', score: 90, level: 'Applied' },
      { id: 'TH-002', name: 'Triage', domain: 'Defensive Operations', score: 80, level: 'Applied' },
      { id: 'TH-003', name: 'Timeline Building', domain: 'Defensive Operations', score: 70, level: 'Practised' },
      { id: 'TH-004', name: 'Fourth Strength', domain: 'Defensive Operations', score: 60, level: 'Practised' },
    ],
    growth_competencies: [
      { id: 'NET-001', name: 'Network Hardening', domain: 'Network Systems', score: 20, level: 'Novice' },
      { id: 'IR-001', name: 'Containment', domain: 'Incident Response', score: 30, level: 'Novice' },
    ],
    evidence_total: 12,
    recent_total: 2,
  },
  growth: { note: 'Recent means a completion in the last 30 days.' },
  pace: null,
  directions: [
    {
      role_id: 'soc-analyst',
      title: 'SOC Analyst',
      family: 'Defensive Operations',
      colour: 'green',
      fit_score: 72,
      fit_label: 'Worth exploring',
      evidence_score: 68,
      interest_score: null,
      growth_score: 25,
      why: ['Defensive evidence is 68% of the pathway target.'],
      next_experiment: 'Try Network Hardening.',
      readiness_rating: 'Developing',
      external_boost: 0,
    },
  ],
  external_credentials: [],
  next_step: 'Try Network Hardening.',
  disclaimer: 'The GPS is a direction aid.',
}

const stubs = { 'router-link': { template: '<a><slot /></a>' } }
const mountGps = () => mount(CareerGps, { global: { stubs } })

describe('CareerGps', () => {
  beforeEach(() => {
    post.mockReset()
    post.mockResolvedValue({ data: GPS })
  })

  it('shows strengths and growth areas before the optional questions', async () => {
    const wrapper = mountGps()
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/profile/gps', { answers: {} })
    const text = wrapper.text()
    expect(text).toContain('Strengths and growth areas')
    expect(text).toContain('Strengths')
    expect(text).toContain('Growth areas')
    expect(text).toContain('Packet Analysis')
    expect(text).toContain('Network Hardening')
    expect(text).not.toContain('Fourth Strength')

    const details = wrapper.find('details.gps-optional')
    expect(details.exists()).toBe(true)
    expect(details.attributes('open')).toBeUndefined()

    expect(text).toContain('SOC Analyst')
    expect(text).toContain('Domain evidence')
    expect(wrapper.find('.gps-domains-details').exists()).toBe(true)
  })

  it('offers a direct consent action when the GPS is blocked by consent', async () => {
    post.mockRejectedValue({
      response: {
        status: 403,
        data: { detail: 'Cyber Gps consent is not granted. Re-enable it from Privacy and consent.' },
      },
    })
    const wrapper = mountGps()
    await flushPromises()
    expect(wrapper.text()).toContain('Open Privacy & consent')
    expect(wrapper.find('.gps-state--error a').exists()).toBe(true)
  })

  it('falls back to a growth prompt when the API has no growth list yet', async () => {
    post.mockResolvedValue({
      data: {
        ...GPS,
        where_you_are: { ...GPS.where_you_are, growth_competencies: undefined },
      },
    })
    const wrapper = mountGps()
    await flushPromises()
    expect(wrapper.text()).toContain('Practice across another competency')
  })
})
