import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post, route } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
  route: { params: { labId: '12' }, query: {} },
}))

vi.mock('../../api/axios', () => ({
  default: { get, post },
}))

vi.mock('vue-router', () => ({
  useRoute: () => route,
}))

import SubmissionQueue from '../SubmissionQueue.vue'

const row = {
  id: 7,
  user_id: 3,
  username: 'learner-one',
  display_name: 'Learner One',
  lab_id: 12,
  status: 'submitted',
  verdict: 'compromise',
  confidence: 'high',
  notebook: {
    finding: 'The host beaconed to c2.test.',
    evidence: 'DNS logs and the process tree.',
    alternative_explanation: 'A scheduled backup could explain the traffic.',
    recommended_response: 'Isolate the host and rotate credentials.',
  },
  timeline: [{ time: '10:01', event: 'Beacon', evidence: 'dns.log' }],
  findings: [{ finding: 'C2 beacon', severity: 'high', evidence: 'dns.log' }],
  detection_text: 'alert dns any any -> any any (msg:"c2.test"; sid:1000001;)',
  attack_mapping: [{ tactic: 'Command and Control', technique: 'T1071', objective: 'Persist', impact: 'Exfiltration' }],
  attempt_count: 1,
  submitted_at: '2026-11-28T10:00:00',
  graded_at: null,
  score: null,
  feedback: null,
  required_sections: ['notebook', 'timeline'],
  notebook_required: true,
  report_questions: ['Which artifact supports your timeline?'],
}

const queue = {
  lab: {
    id: 12,
    slug: 'memory-lab',
    name: 'Windows Memory Review',
    assessment_criteria: [
      'Submit the correct flag.',
      'Explain the timeline with at least one artifact.',
    ],
  },
  submissions: [row],
}

describe('SubmissionQueue', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
  })

  it('lists the queue, shows the notebook, and grades the selected learner', async () => {
    get.mockResolvedValue({ data: queue })
    post.mockResolvedValue({
      data: {
        ...row,
        status: 'graded',
        score: 88,
        feedback: 'Clear timeline.',
        graded_at: '2026-11-28T12:00:00',
      },
    })

    const wrapper = mount(SubmissionQueue)
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/admin/labs/12/submissions')
    expect(wrapper.text()).toContain('Windows Memory Review')
    expect(wrapper.text()).toContain('Learner One')
    expect(wrapper.text()).toContain('Explain the timeline with at least one artifact.')
    expect(wrapper.text()).toContain('The host beaconed to c2.test.')
    expect(wrapper.text()).toContain('alert dns any any')
    expect(wrapper.text()).toContain('T1071')

    await wrapper.get('[data-field="score"]').setValue('88')
    await wrapper.get('[data-field="feedback"]').setValue('Clear timeline.')

    const gradeButton = wrapper
      .findAll('button')
      .find((button) => button.text() === 'Grade')
    await gradeButton.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/admin/submissions/7/grade', {
      score: 88,
      feedback: 'Clear timeline.',
      verdict_override: null,
    })
    expect(wrapper.text()).toContain('Grade recorded.')
    expect(wrapper.text()).toContain('Regrade')
  })

  it('sends an optional verdict override on a regrade', async () => {
    get.mockResolvedValue({
      data: {
        ...queue,
        submissions: [{
          ...row,
          status: 'graded',
          score: 70,
          feedback: 'First pass.',
          graded_at: '2026-11-28T11:00:00',
        }],
      },
    })
    post.mockResolvedValue({
      data: {
        ...row,
        status: 'graded',
        verdict: 'critical',
        score: 91,
        feedback: 'Corrected verdict.',
      },
    })

    const wrapper = mount(SubmissionQueue)
    await flushPromises()

    expect(wrapper.text()).toContain('Regrade')
    await wrapper.get('[data-field="score"]').setValue('91')
    await wrapper.get('[data-field="verdict-override"]').setValue('critical')

    const regradeButton = wrapper
      .findAll('button')
      .find((button) => button.text() === 'Regrade')
    await regradeButton.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/admin/submissions/7/grade', {
      score: 91,
      feedback: 'First pass.',
      verdict_override: 'critical',
    })
    expect(wrapper.text()).toContain('Grade updated.')
  })

  it('shows the API detail when the queue is denied', async () => {
    get.mockRejectedValue({
      response: {
        status: 403,
        data: { detail: 'You do not grade submissions for this exercise.' },
      },
    })

    const wrapper = mount(SubmissionQueue)
    await flushPromises()

    expect(wrapper.text()).toContain('You do not grade submissions for this exercise.')
  })
})
