import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import CohortOverview from '../CohortOverview.vue'

const baseOverview = {
  summary: {
    enrolled_learners: 10,
    started_learners: 8,
    completed_learners: 4,
  },
}

const baseCompetency = {
  minimum_cohort_size: 5,
  axes: [
    { key: 'strong', label: 'Strong area', cohort_median: 88, learners_with_evidence: 8, suppressed: false },
    { key: 'weak', label: 'Weak area', cohort_median: 52, learners_with_evidence: 7, suppressed: false },
    { key: 'low', label: 'Low evidence area', cohort_median: 70, learners_with_evidence: 2, suppressed: false },
    { key: 'none', label: 'No evidence area', cohort_median: null, learners_with_evidence: 0, suppressed: true },
    { key: 'hidden', label: 'Suppressed area', cohort_median: null, learners_with_evidence: 3, suppressed: true },
  ],
}

const baseExercises = [
  {
    lab_id: 1,
    lab_name: 'Broken Lab',
    cohort_state: 'available',
    completion_rate: 60,
    abandonment_rate: 20,
    technical_failures: 3,
    technical_failure_rate: 15,
  },
  {
    lab_id: 2,
    lab_name: 'Friction Lab',
    cohort_state: 'available',
    completion_rate: 40,
    abandonment_rate: 45,
    technical_failures: 0,
    technical_failure_rate: 0,
  },
  {
    lab_id: 3,
    lab_name: 'Suppressed Lab',
    cohort_state: 'suppressed',
    completion_rate: null,
    abandonment_rate: null,
    technical_failures: 9,
    technical_failure_rate: 99,
  },
]

describe('CohortOverview', () => {
  it('shows the cohort funnel and largest drop-off', () => {
    const wrapper = mount(CohortOverview, {
      props: { overview: baseOverview, competency: baseCompetency, exercises: baseExercises },
    })
    const text = wrapper.text()
    expect(text).toContain('Cohort progression')
    expect(text).toContain('Enrolled')
    expect(text).toContain('8 (80%)')
    expect(text).toContain('4 (40%)')
    expect(text).toContain('Largest drop-off:')
    expect(text).toContain('after “Started a lab” before “Completed a lab”')
  })

  it('ranks weakest competency areas and labels evidence qualifiers', () => {
    const wrapper = mount(CohortOverview, {
      props: { overview: baseOverview, competency: baseCompetency, exercises: baseExercises },
    })
    const rows = wrapper.findAll('.cohort-weakest__item')
    expect(rows.length).toBe(5)
    expect(rows[0].text()).toContain('Weak area')
    expect(rows[0].text()).toContain('52')
    expect(rows[0].text()).toContain('Low score')
    expect(rows[1].text()).toContain('Low evidence area')
    expect(rows[1].text()).toContain('Low evidence')
    expect(rows[2].text()).toContain('Strong area')
    expect(rows[2].text()).toContain('On track')
    const suppressed = wrapper.findAll('.cohort-weakest__item').map((row) => row.text())
    expect(suppressed.slice(3).join(' ')).toContain('No evidence')
    expect(suppressed.slice(3).join(' ')).toContain('Suppressed')
  })

  it('separates technical failures from learning friction and hides suppressed rows', () => {
    const wrapper = mount(CohortOverview, {
      props: { overview: baseOverview, competency: baseCompetency, exercises: baseExercises },
    })
    const text = wrapper.text()
    expect(text).toContain('Technical failures')
    expect(text).toContain('Broken Lab')
    expect(text).toContain('3 error sessions')
    expect(text).toContain('Learning friction')
    expect(text).toContain('Friction Lab')
    expect(text).toContain('40% completed')
    expect(text).toContain('45% abandoned')
    expect(text).not.toContain('Suppressed Lab')
    // The broken lab has healthy completion/abandonment and must not be
    // presented as learning friction just because it has some session errors.
    const frictionList = wrapper.findAll('.cohort-signals__group')[1]
    expect(frictionList.text()).not.toContain('Broken Lab')
  })

  it('handles missing evidence without inventing values', () => {
    const wrapper = mount(CohortOverview, {
      props: {
        overview: { summary: { enrolled_learners: 0, started_learners: 0, completed_learners: 0 } },
        competency: { axes: [] },
        exercises: [],
      },
    })
    const text = wrapper.text()
    expect(text).toContain('No enrolled learners are available yet.')
    expect(text).toContain('No competency evidence has been recorded yet.')
    expect(text).toContain('No session errors recorded.')
    expect(text).toContain('No exercises above the completion or abandonment thresholds.')
  })
})
