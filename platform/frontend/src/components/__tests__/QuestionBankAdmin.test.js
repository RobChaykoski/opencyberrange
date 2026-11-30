import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post } = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }))
vi.mock('../../api/axios', () => ({ default: { get, post } }))

import QuestionBankAdmin from '../QuestionBankAdmin.vue'

const question = {
  key: 'lab:lab-one:q1',
  source: 'lab',
  source_ref: 'lab-one',
  source_label: 'Lab One',
  question_id: 'q1',
  prompt: 'What is the control?',
  options: ['Correct', 'Wrong A', 'Wrong B'],
  correct: 0,
  answer: 'Correct',
  explanation: 'The first authored option is correct.',
  reference: { label: '', url: '' },
  difficulty: 'beginner',
  domain: '',
  objective: '',
  content_hash: 'abc123',
  review: {
    status: 'unreviewed',
    stored_status: 'unreviewed',
    note: '',
    reviewed_by: null,
    reviewed_at: null,
    changed_since_review: false,
  },
}

function mountPanel() {
  return mount(QuestionBankAdmin)
}

beforeEach(() => {
  get.mockReset()
  post.mockReset()
  get.mockImplementation((url) => {
    if (url === '/admin/question-banks') {
      return Promise.resolve({ data: { pathways: [], validation: null } })
    }
    if (url === '/admin/question-banks/all') {
      return Promise.resolve({
        data: {
          summary: {
            total: 1,
            reviewed: 0,
            unreviewed: 1,
            flagged: 0,
            correct_first: 1,
            by_source: { lab: 1 },
            by_status: { unreviewed: 1 },
          },
          questions: [structuredClone(question)],
        },
      })
    }
    return Promise.reject(new Error(url))
  })
  post.mockResolvedValue({
    data: {
      ...structuredClone(question),
      review: {
        status: 'reviewed',
        stored_status: 'reviewed',
        note: 'Checked.',
        reviewed_by: 'admin',
        reviewed_at: '2026-11-30T12:00:00',
        changed_since_review: false,
      },
    },
  })
})

describe('QuestionBankAdmin', () => {
  it('shows every question with its answer in the all-questions view', async () => {
    const wrapper = mountPanel()
    await flushPromises()

    const tab = wrapper.findAll('button').find((button) => button.text().startsWith('All questions'))
    await tab.trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('What is the control?')
    expect(wrapper.text()).toContain('Correct answer')
    expect(wrapper.text()).toContain('Unreviewed')
    expect(wrapper.text()).toContain('authored with the answer first')
  })

  it('records a human review and updates the status', async () => {
    const wrapper = mountPanel()
    await flushPromises()
    const tab = wrapper.findAll('button').find((button) => button.text().startsWith('All questions'))
    await tab.trigger('click')
    await flushPromises()

    const reviewButton = wrapper.findAll('button').find((button) => button.text() === 'Mark reviewed')
    await reviewButton.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/admin/question-banks/reviews', {
      key: 'lab:lab-one:q1',
      status: 'reviewed',
      note: '',
      content_hash: 'abc123',
    })
    expect(wrapper.text()).toContain('Reviewed by admin')
  })
})
