import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { post } = vi.hoisted(() => ({ post: vi.fn() }))
vi.mock('../../api/axios', () => ({ default: { post } }))

import StuckHelp from '../StuckHelp.vue'

beforeEach(() => {
  post.mockReset()
  post.mockResolvedValue({
    data: { ticket_key: 'SUP-000042', status: 'open' },
  })
})

describe('StuckHelp', () => {
  it('sends a help request and shows the ticket key', async () => {
    const wrapper = mount(StuckHelp, {
      props: { labSlug: 'linux-1-1-ssh-service-detection', step: 'step 2' },
    })
    await wrapper.find('textarea').setValue('I cannot find the workbook page.')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/support/requests', {
      lab_slug: 'linux-1-1-ssh-service-detection',
      step: 'step 2',
      message: 'I cannot find the workbook page.',
      contact_email: undefined,
      journey_stage: 'first-lab',
    })
    expect(wrapper.text()).toContain('SUP-000042')
    expect(wrapper.text()).toContain('A person has been notified')
  })
})
