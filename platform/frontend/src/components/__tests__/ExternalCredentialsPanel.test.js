import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const get = vi.fn()
const post = vi.fn()
const put = vi.fn()
const del = vi.fn()
vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
    put: (...args) => put(...args),
    delete: (...args) => del(...args),
  },
}))

import ExternalCredentialsPanel from '../ExternalCredentialsPanel.vue'

const CATALOGUE = {
  version: '1.0',
  reviewed_at: '2026-12-21',
  subjects: [
    {
      key: 'wellbeing',
      label: 'Wellbeing and sustainable security work',
      summary: 'Recognise stress and alert fatigue.',
      career_family_keys: ['defensive', 'leadership'],
      track_slugs: ['beginning-cybersecurity'],
      competency_ids: ['PROF-004'],
    },
    {
      key: 'osint',
      label: 'OSINT and online research',
      summary: 'Verify sources.',
      career_family_keys: ['intel', 'investigative'],
      track_slugs: ['osint'],
      competency_ids: ['OSINT-001'],
    },
  ],
  opportunities: [
    {
      id: 'centri-mental-health',
      title: 'Mental Health in Cybersecurity',
      provider: 'Centri',
      url: 'https://www.centri.org/courses/mental-health-in-cybersecurity',
      kind: 'course',
      cost: 'free',
      duration: 'approx. 1 hour',
      credential: 'Certificate of completion',
      credential_type: 'course',
      subjects: ['wellbeing'],
      subject_labels: ['Wellbeing and sustainable security work'],
    },
  ],
  starter_lab_ideas: [
    {
      id: 'idea-1',
      title: 'Shift check-in: spotting alert fatigue',
      outline: 'Read a synthetic monitoring log.',
    },
  ],
}

const CREDENTIAL = {
  id: 7,
  title: 'Mental Health in Cybersecurity',
  issuer: 'Centri',
  credential_type: 'course',
  opportunity_id: 'centri-mental-health',
  subject: 'wellbeing',
  subject_label: 'Wellbeing and sustainable security work',
  career_family_keys: ['defensive', 'leadership'],
  credential_url: 'https://www.centri.org/courses/mental-health-in-cybersecurity',
  earned_at: '2026-12-20',
  verification: 'self_reported',
}

function mockLoad(credentials = [CREDENTIAL]) {
  get.mockImplementation((url) => {
    if (url === '/profile/external-credentials') {
      return Promise.resolve({
        data: {
          credentials,
          credential_types: ['course', 'certification', 'program', 'practice', 'degree', 'training', 'other'],
        },
      })
    }
    if (url === '/profile/learning-opportunities') {
      return Promise.resolve({ data: CATALOGUE })
    }
    return Promise.reject(new Error(`unexpected url ${url}`))
  })
}

describe('ExternalCredentialsPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    put.mockReset()
    del.mockReset()
  })

  it('loads credentials and opportunities by subject with starter references', async () => {
    mockLoad()
    const wrapper = mount(ExternalCredentialsPanel)
    await flushPromises()

    expect(get).toHaveBeenCalledWith('/profile/external-credentials')
    expect(get).toHaveBeenCalledWith('/profile/learning-opportunities')
    expect(wrapper.text()).toContain('Mental Health in Cybersecurity')
    expect(wrapper.text()).toContain('Self-reported')
    expect(wrapper.text()).toContain('Wellbeing and sustainable security work')
    expect(wrapper.text()).toContain('Starter-lab references for Beginning Cybersecurity')
    expect(wrapper.text()).toContain('Shift check-in: spotting alert fatigue')
    const link = wrapper.find('a[href="https://www.centri.org/courses/mental-health-in-cybersecurity"]')
    expect(link.exists()).toBe(true)
  })

  it('prefills the form from a curated opportunity and posts a mapped credential', async () => {
    mockLoad([])
    post.mockResolvedValue({ data: { id: 9 } })
    const wrapper = mount(ExternalCredentialsPanel)
    await flushPromises()

    await wrapper.find('#external-opportunity').setValue('centri-mental-health')
    expect(wrapper.find('#external-title').element.value).toBe('Mental Health in Cybersecurity')
    expect(wrapper.find('#external-issuer').element.value).toBe('Centri')
    expect(wrapper.find('#external-subject').element.value).toBe('wellbeing')

    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith(
      '/profile/external-credentials',
      expect.objectContaining({
        title: 'Mental Health in Cybersecurity',
        issuer: 'Centri',
        opportunity_id: 'centri-mental-health',
        subject: 'wellbeing',
        credential_type: 'course',
      }),
    )
    expect(wrapper.emitted('changed')).toBeTruthy()
  })

  it('edits and deletes a credential through the API', async () => {
    mockLoad()
    put.mockResolvedValue({ data: CREDENTIAL })
    del.mockResolvedValue({ data: null })
    const wrapper = mount(ExternalCredentialsPanel)
    await flushPromises()

    const editButton = wrapper.findAll('button').find((button) => button.text() === 'Edit')
    await editButton.trigger('click')
    expect(wrapper.find('#external-title').element.value).toBe('Mental Health in Cybersecurity')
    await wrapper.find('form').trigger('submit')
    await flushPromises()
    expect(put).toHaveBeenCalledWith(
      '/profile/external-credentials/7',
      expect.objectContaining({ title: 'Mental Health in Cybersecurity' }),
    )

    const deleteButton = wrapper.findAll('button').find((button) => button.text() === 'Delete')
    await deleteButton.trigger('click')
    const confirmButton = wrapper.findAll('button').find((button) => button.text() === 'Confirm delete')
    await confirmButton.trigger('click')
    await flushPromises()
    expect(del).toHaveBeenCalledWith('/profile/external-credentials/7')
  })
})
