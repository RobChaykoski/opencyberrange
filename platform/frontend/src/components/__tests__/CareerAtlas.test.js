import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import CareerAtlas from '../CareerAtlas.vue'

describe('CareerAtlas score display', () => {
  it('shows an unmeasured state instead of zero when there is no DNA evidence', () => {
    const wrapper = mount(CareerAtlas, {
      props: {
        dna: { class: { class_name: 'Recruit' }, overall: null, tier: 'Unranked' },
        atlas: { summary: { unlocked: 0 }, families: [], regions: [] },
      },
    })
    expect(wrapper.text()).toContain('No practice evidence yet')
    expect(wrapper.text()).not.toContain('0/99')
  })

  it('shows the score when evidence exists', () => {
    const wrapper = mount(CareerAtlas, {
      props: {
        dna: { class: { class_name: 'Recruit' }, overall: 42, tier: 'Practitioner' },
        atlas: { summary: { unlocked: 0 }, families: [], regions: [] },
      },
    })
    expect(wrapper.text()).toContain('42/99')
    expect(wrapper.text()).not.toContain('No practice evidence yet')
  })

  it('shows mapped opportunities and self-reported credentials in the family detail', () => {
    const family = {
      key: 'defensive',
      label: 'Defensive Security / SOC',
      summary: 'Detect, triage, and respond.',
      branch: 'defender',
      branch_label: 'Defender',
      match_score: 15,
      practice_score: 0,
      external_credential_points: 15,
      external_credential_count: 1,
      evidence_count: 0,
      dimension_average: 0,
      unlock_state: 'next',
      unlock_hint: 'One or two more labs unlock it.',
      next_step: 'Write a triage path.',
      recommended: true,
      roles: [],
      learning_opportunities: [
        {
          id: 'centri-mental-health',
          title: 'Mental Health in Cybersecurity',
          provider: 'Centri',
          url: 'https://www.centri.org/courses/mental-health-in-cybersecurity',
          kind: 'course',
          cost: 'free',
          subject_labels: ['Wellbeing and sustainable security work'],
        },
      ],
      external_credentials: [
        { id: 1, title: 'Mental Health in Cybersecurity', issuer: 'Centri' },
      ],
    }
    const wrapper = mount(CareerAtlas, {
      props: {
        dna: { class: { class_name: 'Recruit' }, overall: 0, tier: 'Unranked' },
        atlas: {
          version: '2026.3',
          summary: { unlocked: 0, families: 1 },
          regions: [{ key: 'ca', label: 'Canada', currency: 'CAD' }],
          sources: [],
          branches: [],
          families: [family],
          recommended_family_key: 'defensive',
        },
      },
    })
    expect(wrapper.text()).toContain('Further learning & external credentials')
    expect(wrapper.text()).toContain('+15 supporting points')
    expect(wrapper.text()).toContain('Mental Health in Cybersecurity')
    expect(wrapper.text()).toContain('Wellbeing and sustainable security work')
    expect(
      wrapper.find('a[href="https://www.centri.org/courses/mental-health-in-cybersecurity"]').exists(),
    ).toBe(true)
  })
})
