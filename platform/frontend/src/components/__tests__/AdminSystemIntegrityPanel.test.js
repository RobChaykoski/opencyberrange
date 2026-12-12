import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemIntegrityPanel from '../AdminSystemIntegrityPanel.vue'

const get = vi.fn()
const post = vi.fn()
vi.mock('../../api/axios', () => ({
  default: { get: (...args) => get(...args), post: (...args) => post(...args) },
}))

const payload = {
  status: 'warning',
  label: 'Two unattributed writes need review',
  message: 'The ledger recorded writes without an authenticated actor.',
  entries: 12345,
  last_entry_at: '2026-12-11T00:00:00Z',
  unattributed_7d: 2,
  unreviewed_7d: 1,
  coverage_tables: 16,
  checked_at: '2026-12-11T00:00:00Z',
  unattributed: [
    { table: 'users', operation: 'UPDATE', count: 2 },
    {
      table: 'labs',
      operation: 'INSERT',
      count: 1,
      review: {
        decision: 'expected',
        reviewed_by: 'swocts',
        reviewed_at: '2026-12-10T00:00:00Z',
        note: 'Traced to the deploy migration.',
      },
    },
  ],
}

async function mountPanel() {
  const wrapper = mount(AdminSystemIntegrityPanel)
  await vi.waitFor(() => expect(wrapper.text()).toContain('Data integrity'))
  return wrapper
}

describe('AdminSystemIntegrityPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    get.mockResolvedValue({ data: payload })
  })

  it('fetches on mount and renders the ledger summary', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.text()).toContain('12,345'))

    expect(get).toHaveBeenCalledWith('/admin/system/data-integrity')
    expect(wrapper.text()).toContain('Two unattributed writes need review')
    expect(wrapper.text()).toContain('16')
    expect(wrapper.find('.integrity-summary--warning').exists()).toBe(true)
    expect(wrapper.text()).toContain('Traced to the deploy migration.')
    expect(wrapper.text()).toContain('swocts')
  })

  it('shows a form only for rows that have no review yet', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('.integrity-table').exists()).toBe(true))

    expect(wrapper.findAll('.integrity-review-form')).toHaveLength(1)
    expect(wrapper.findAll('.integrity-badge')).toHaveLength(1)
    expect(wrapper.find('.integrity-badge--expected').text()).toBe('Expected')
  })

  it('refuses to submit without the authorization confirmation', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('form').exists()).toBe(true))

    await wrapper.find('form').trigger('submit.prevent')
    expect(post).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('Confirm that you are authorized')
  })

  it('refuses a note shorter than ten characters', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('form').exists()).toBe(true))

    await wrapper.find('input[type="checkbox"]').setValue(true)
    await wrapper.find('textarea').setValue('short')
    await wrapper.find('form').trigger('submit.prevent')

    expect(post).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('at least 10 characters')
  })

  it('records the review and reloads the ledger', async () => {
    post.mockResolvedValue({ data: { message: 'Review recorded.' } })
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('form').exists()).toBe(true))

    await wrapper.find('input[type="checkbox"]').setValue(true)
    await wrapper.find('textarea').setValue('  Matched the deploy window.  ')
    await wrapper.find('form').trigger('submit.prevent')

    await vi.waitFor(() => expect(wrapper.text()).toContain('Review recorded.'))
    expect(post).toHaveBeenCalledWith('/admin/system/data-integrity/review', {
      table: 'users',
      operation: 'UPDATE',
      decision: 'expected',
      note: 'Matched the deploy window.',
    })
    expect(get).toHaveBeenCalledTimes(2)
  })

  it('reports a failed load instead of an empty table', async () => {
    get.mockRejectedValueOnce({ response: { data: { detail: 'Not allowed' } } })
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.text()).toContain('Not allowed'))

    expect(wrapper.find('.integrity-table').exists()).toBe(false)
  })

  it('refreshes from the header button', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(get).toHaveBeenCalledTimes(1))

    await wrapper.find('.panel-header button').trigger('click')
    await vi.waitFor(() => expect(get).toHaveBeenCalledTimes(2))
  })
})
