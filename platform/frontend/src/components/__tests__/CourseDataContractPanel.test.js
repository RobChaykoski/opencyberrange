import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, post, put } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
  put: vi.fn(),
}))

vi.mock('../../api/axios', () => ({ default: { get, post, put } }))

import CourseDataContractPanel from '../CourseDataContractPanel.vue'

const contract = {
  id: 1,
  course_id: 4,
  version: '1.0',
  supported_modes: ['A', 'B'],
  default_mode: 'A',
  required_processing: ['grading', 'platform_security'],
  optional_processing: ['portfolio_publication'],
  unsupported_consequences: {
    C: 'Your exported evidence is deleted at course end.',
  },
  published_at: '2026-11-20T10:00:00',
}

function mockLoad(consent = null) {
  get.mockReset()
  get.mockImplementation((url) => {
    if (url === '/courses/4/data-contract') {
      return Promise.resolve({ data: contract })
    }
    if (url === '/courses/4/consent') {
      return Promise.resolve({ data: { consent } })
    }
    return Promise.reject(new Error(`unexpected ${url}`))
  })
}

describe('CourseDataContractPanel', () => {
  beforeEach(() => {
    post.mockReset()
    put.mockReset()
    mockLoad()
  })

  it('shows every mode and what an unsupported one costs', async () => {
    const wrapper = mount(CourseDataContractPanel, { props: { courseId: 4 } })
    await flushPromises()

    expect(wrapper.text()).toContain('Version 1.0')
    expect(wrapper.text()).toContain('Standard')
    expect(wrapper.text()).toContain('Learner-controlled')
    expect(wrapper.text()).toContain('Your exported evidence is deleted at course end.')

    const radios = wrapper.findAll('input[type="radio"]')
    const modeC = radios.find((radio) => radio.element.value === 'C')
    expect(modeC.attributes('disabled')).toBeDefined()
  })

  it('records the chosen mode and optional purposes', async () => {
    put.mockResolvedValue({ data: {} })
    const wrapper = mount(CourseDataContractPanel, { props: { courseId: 4 } })
    await flushPromises()

    const optional = wrapper.find('input[type="checkbox"]')
    await optional.setValue(true)

    const button = wrapper
      .findAll('button')
      .find((item) => item.text() === 'Record consent')
    await button.trigger('click')
    await flushPromises()

    expect(put).toHaveBeenCalledWith('/courses/4/consent', {
      contract_version: '1.0',
      mode: 'A',
      purposes: { portfolio_publication: 'granted' },
    })
  })

  it('shows existing consent and withdraws it', async () => {
    mockLoad({
      contract_version: '1.0',
      mode: 'B',
      purposes: { portfolio_publication: 'granted' },
      granted_at: '2026-11-21T09:00:00',
      withdrawn_at: null,
    })
    post.mockResolvedValue({ data: { withdrawn: true } })

    const wrapper = mount(CourseDataContractPanel, { props: { courseId: 4 } })
    await flushPromises()

    expect(wrapper.text()).toContain('mode B')
    const withdraw = wrapper
      .findAll('button')
      .find((item) => item.text() === 'Withdraw consent')
    await withdraw.trigger('click')
    expect(wrapper.text()).toContain('future exports that need your consent will be refused')

    const confirm = wrapper
      .findAll('button')
      .find((item) => item.text() === 'Yes, withdraw')
    await confirm.trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/courses/4/consent/withdraw', {})
  })

  it('publishes a new version with a consequence for each unsupported mode', async () => {
    post.mockResolvedValue({ data: { id: 2 } })
    const wrapper = mount(CourseDataContractPanel, {
      props: { courseId: 4, isInstructor: true },
    })
    await flushPromises()

    await wrapper.find('input[type="text"]').setValue('1.1')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/courses/4/data-contract', {
      version: '1.1',
      supported_modes: ['A', 'B'],
      default_mode: 'A',
      required_processing: ['grading', 'platform_security'],
      optional_processing: ['portfolio_publication'],
      unsupported_consequences: {
        C: 'Your exported evidence is deleted at course end.',
      },
    })
  })
})
