import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { post } = vi.hoisted(() => ({ post: vi.fn() }))
vi.mock('../../api/axios', () => ({ default: { post } }))

import ReportIssue from '../ReportIssue.vue'

describe('ReportIssue', () => {
  beforeEach(() => post.mockReset())

  it('sends the lab, category and message', async () => {
    post.mockResolvedValue({ data: { id: 1 } })
    const wrapper = mount(ReportIssue, { props: { labSlug: 'linux-1-1' } })
    await wrapper.find('textarea').setValue('The flag is rejected though the output matches.')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/issues', {
      lab_slug: 'linux-1-1',
      step: undefined,
      category: 'bug',
      message: 'The flag is rejected though the output matches.',
      is_anonymous: false,
    })
    expect(wrapper.text()).toContain('Report sent')
  })

  it('keeps the submit disabled until the description is useful', async () => {
    const wrapper = mount(ReportIssue, { props: { labSlug: 'linux-1-1' } })
    const button = wrapper.find('button[type="submit"]')
    expect(button.attributes('disabled')).toBeDefined()
    await wrapper.find('textarea').setValue('Long enough to send.')
    expect(button.attributes('disabled')).toBeUndefined()
  })
})
