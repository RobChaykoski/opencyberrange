import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, put, post, route, back, push } = vi.hoisted(() => ({
  get: vi.fn(),
  put: vi.fn(),
  post: vi.fn(),
  route: { params: { labId: '12' }, query: {} },
  back: vi.fn(),
  push: vi.fn(),
}))

vi.mock('../../api/axios', () => ({
  default: { get, put, post },
}))

vi.mock('vue-router', () => ({
  useRoute: () => route,
  useRouter: () => ({ back, push }),
}))

import LabSubmission from '../LabSubmission.vue'

const requirements = {
  required_sections: ['notebook'],
  notebook_required: true,
  report_questions: ['Which artifact supports your timeline?'],
  assessment_criteria: [],
}

function submission(overrides = {}) {
  return {
    id: 4,
    lab_id: 12,
    status: 'draft',
    verdict: null,
    confidence: null,
    notebook: null,
    timeline: null,
    findings: null,
    detection_text: null,
    attack_mapping: null,
    attempt_count: 0,
    submitted_at: null,
    graded_at: null,
    score: null,
    feedback: null,
    required_sections: ['notebook'],
    notebook_required: true,
    report_questions: [],
    ...overrides,
  }
}

function notFound() {
  return { response: { status: 404 } }
}

function loadAsNewDraft() {
  get.mockImplementation((url) => {
    if (url === '/labs/12/submission/requirements') {
      return Promise.resolve({ data: requirements })
    }
    return Promise.reject(notFound())
  })
}

describe('LabSubmission', () => {
  beforeEach(() => {
    get.mockReset()
    put.mockReset()
    post.mockReset()
    back.mockReset()
    push.mockReset()
  })

  it('offers a visible way back to the exercise', async () => {
    loadAsNewDraft()
    const wrapper = mount(LabSubmission)
    await flushPromises()

    const button = wrapper.findAll('button').find((item) => item.text().includes('Back to exercise'))
    expect(button).toBeTruthy()
    await button.trigger('click')
    // jsdom starts with a one-entry history, so the component falls back to the
    // exercise catalogue; a real workspace has history and uses back().
    expect(
      back.mock.calls.length > 0
      || push.mock.calls.some((args) => args[0] === '/exercises'),
    ).toBe(true)
  })

  it('treats a 404 as a new draft, then saves and submits the notebook', async () => {
    loadAsNewDraft()
    put.mockResolvedValue({
      data: submission({
        id: 4,
        verdict: 'compromise',
        notebook: { finding: 'Beacon to c2.test', evidence: '', alternative_explanation: '', recommended_response: '' },
      }),
    })
    post.mockResolvedValue({
      data: submission({
        id: 4,
        status: 'submitted',
        attempt_count: 1,
        verdict: 'compromise',
        notebook: { finding: 'Beacon to c2.test' },
        submitted_at: '2026-11-28T10:00:00',
      }),
    })

    const wrapper = mount(LabSubmission)
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/labs/12/submission/requirements')
    expect(get).toHaveBeenCalledWith('/labs/12/submission')
    expect(wrapper.text()).toContain('Which artifact supports your timeline?')
    expect(wrapper.text()).toContain('New draft')

    await wrapper.get('[data-field="notebook-finding"]').setValue('Beacon to c2.test')
    await wrapper.get('[data-field="verdict"]').setValue('compromise')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(put).toHaveBeenCalledTimes(1)
    const [url, payload] = put.mock.calls[0]
    expect(url).toBe('/labs/12/submission')
    expect(payload.verdict).toBe('compromise')
    expect(payload.notebook).toEqual({
      finding: 'Beacon to c2.test',
      evidence: '',
      alternative_explanation: '',
      recommended_response: '',
    })
    expect(payload.timeline).toEqual([])
    expect(wrapper.text()).toContain('Draft saved.')

    const submitButton = wrapper
      .findAll('button')
      .find((button) => button.text().includes('Submit for grading'))
    await submitButton.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/labs/12/submission/submit')
    expect(wrapper.text()).toContain('Submitted for grading.')
    expect(wrapper.text()).toContain('Attempt 1')
  })

  it('saves the draft before submitting when nothing has been saved yet', async () => {
    loadAsNewDraft()
    put.mockResolvedValue({
      data: submission({
        id: 4,
        verdict: 'compromise',
        notebook: { finding: 'Beacon to c2.test' },
      }),
    })
    post.mockResolvedValue({
      data: submission({
        id: 4,
        status: 'submitted',
        attempt_count: 1,
        verdict: 'compromise',
        notebook: { finding: 'Beacon to c2.test' },
        submitted_at: '2026-11-29T10:00:00',
      }),
    })

    const wrapper = mount(LabSubmission)
    await flushPromises()

    await wrapper.get('[data-field="notebook-finding"]').setValue('Beacon to c2.test')
    await wrapper.get('[data-field="verdict"]').setValue('compromise')

    const submitButton = wrapper
      .findAll('button')
      .find((button) => button.text().includes('Submit for grading'))
    await submitButton.trigger('click')
    await flushPromises()

    expect(put).toHaveBeenCalledTimes(1)
    expect(put.mock.calls[0][0]).toBe('/labs/12/submission')
    expect(post).toHaveBeenCalledWith('/labs/12/submission/submit')
    expect(wrapper.text()).toContain('Submitted for grading.')
    expect(wrapper.text()).not.toContain('No submission found')
  })

  it('shows the flag-only notice and locks a graded submission', async () => {
    get.mockImplementation((url) => {
      if (url === '/labs/12/submission/requirements') {
        return Promise.resolve({
          data: {
            required_sections: [],
            notebook_required: false,
            report_questions: [],
            assessment_criteria: [],
          },
        })
      }
      return Promise.resolve({
        data: submission({
          status: 'graded',
          score: 88,
          feedback: 'Clear timeline and a defensible alternative.',
          notebook: { finding: 'Beacon to c2.test' },
          attempt_count: 2,
          graded_at: '2026-11-28T12:00:00',
        }),
      })
    })

    const wrapper = mount(LabSubmission)
    await flushPromises()

    expect(wrapper.text()).toContain('graded by its flag')
    expect(wrapper.text()).toContain('88')
    expect(wrapper.text()).toContain('Clear timeline and a defensible alternative.')
    expect(wrapper.get('fieldset').attributes('disabled')).toBeDefined()
    expect(wrapper.text()).not.toContain('Save draft')
  })

  it('shows the API detail when the submission cannot be loaded', async () => {
    get.mockImplementation((url) => {
      if (url === '/labs/12/submission/requirements') {
        return Promise.resolve({ data: requirements })
      }
      return Promise.reject({ response: { status: 403, data: { detail: 'Exercise is not available.' } } })
    })

    const wrapper = mount(LabSubmission)
    await flushPromises()

    expect(wrapper.text()).toContain('Exercise is not available.')
  })
})
