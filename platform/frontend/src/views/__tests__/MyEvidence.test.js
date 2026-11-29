import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post, downloadBlob } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
  downloadBlob: vi.fn(),
}))

vi.mock('../../api/axios', () => ({ default: { get, post } }))
vi.mock('../../utils/download', () => ({ downloadBlob }))

import MyEvidence from '../MyEvidence.vue'

const record = {
  id: 1,
  source_type: 'lab',
  source_id: 'linux-1-1',
  rubric: { id: 'RUB-1', version: '1' },
  status: 'accepted',
  confidence: 'high',
  collected_at: '2026-11-20T10:00:00',
  content_text: 'answer',
  competencies: [{ competency_id: 'NET-031' }],
  latest_review: null,
  appeals: [],
  contract_status: null,
}

const courses = [
  { id: 3, name: 'Network Defence', code: 'NET-301' },
  { id: 4, name: 'Linux Operations', code: 'LIN-201' },
]

function mockGet() {
  get.mockReset()
  get.mockImplementation((url) => {
    if (url === '/evidence') {
      return Promise.resolve({ data: { evidence: [record] } })
    }
    if (url === '/courses/') {
      return Promise.resolve({ data: { courses } })
    }
    if (url === '/evidence/export') {
      return Promise.resolve({
        data: { records: [{ id: 1 }], mode: 'B', purpose: 'portfolio_publication' },
      })
    }
    return Promise.reject(new Error(`unexpected ${url}`))
  })
}

describe('MyEvidence export', () => {
  beforeEach(() => {
    mockGet()
    post.mockReset()
    downloadBlob.mockReset()
  })

  it('exports the portfolio for the selected course', async () => {
    const wrapper = mount(MyEvidence)
    await flushPromises()

    const button = wrapper
      .findAll('button')
      .find((item) => item.text().includes('Export portfolio'))
    await button.trigger('click')
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/evidence/export', {
      params: { course_id: 3, purpose: 'portfolio_publication' },
    })
    expect(downloadBlob).toHaveBeenCalled()
    expect(wrapper.text()).toContain('Exported 1 record')
  })

  it('shows the refusal when consent does not allow the export', async () => {
    get.mockImplementation((url) => {
      if (url === '/evidence') {
        return Promise.resolve({ data: { evidence: [record] } })
      }
      if (url === '/courses/') {
        return Promise.resolve({ data: { courses } })
      }
      if (url === '/evidence/export') {
        return Promise.reject({
          response: {
            status: 403,
            data: {
              detail:
                "Your consent for course 3 does not allow 'portfolio_publication'.",
            },
          },
        })
      }
      return Promise.reject(new Error(`unexpected ${url}`))
    })

    const wrapper = mount(MyEvidence)
    await flushPromises()
    const button = wrapper
      .findAll('button')
      .find((item) => item.text().includes('Export portfolio'))
    await button.trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('does not allow')
    expect(downloadBlob).not.toHaveBeenCalled()
  })
})
