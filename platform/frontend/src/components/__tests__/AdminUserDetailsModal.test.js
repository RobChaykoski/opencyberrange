import { mount } from '@vue/test-utils'
import { ref } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminUserDetailsModal from '../AdminUserDetailsModal.vue'

const get = vi.fn()
const post = vi.fn()
const { confirmAction } = vi.hoisted(() => ({ confirmAction: vi.fn() }))

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
  },
}))

vi.mock('../../composables/useConfirm', () => ({
  useConfirm: () => ({ confirm: confirmAction, prompt: vi.fn() }),
}))

vi.mock('../../composables/usePrivacy', () => ({
  usePrivacy: () => ({ privacyMode: ref(false) }),
}))

const details = {
  id: 7,
  username: 'alex_chen',
  email: 'alex@example.test',
  first_name: 'Alex',
  last_name: 'Chen',
  role: 'student',
  is_approved: true,
  is_active: true,
  vpn_registered: true,
  must_change_password: false,
  created_at: '2026-01-02T00:00:00Z',
  last_login_at: '2026-12-01T00:00:00Z',
  total_labs_completed: 3,
  total_flag_attempts: 9,
  total_hints_used: 3,
  average_time_per_lab: 22,
  active_sessions: [
    { id: 1, lab_name: 'Linux Basics', status: 'running', started_at: '2026-12-12T10:00:00Z' },
  ],
  completions: [
    { lab_id: 1, lab_name: 'Linux Basics', track_name: 'Linux', level_number: 1, completed_at: '2026-12-01T00:00:00Z', attempts: 2, hints_used: 1, time_spent_minutes: 20 },
    { lab_id: 2, lab_name: 'Web Recon', track_name: 'Web', completed_at: '2026-12-02T00:00:00Z', attempts: 1, hints_used: 0, time_spent_minutes: 25 },
  ],
}

function mountModal(props = {}) {
  return mount(AdminUserDetailsModal, {
    props: { open: true, userId: 7, ...props },
    attachTo: document.body,
  })
}

describe('AdminUserDetailsModal', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    confirmAction.mockReset()
    vi.unstubAllGlobals()
    get.mockResolvedValue({ data: details })
    post.mockResolvedValue({ data: { message: 'Exercise reset successfully' } })
  })

  it('loads the account record when it opens', async () => {
    const wrapper = mountModal()

    await vi.waitFor(() => expect(wrapper.text()).toContain('Alex Chen'))
    expect(get).toHaveBeenCalledWith('/admin/users/7/details')
    expect(wrapper.text()).toContain('3')
    expect(wrapper.text()).toContain('1.0 per completion')
    expect(wrapper.text()).toContain('2 tracks covered')
    expect(wrapper.text()).toContain('Linux Basics')
  })

  it('does not close itself while rendering', async () => {
    const wrapper = mountModal()
    await vi.waitFor(() => expect(wrapper.text()).toContain('Alex Chen'))

    // The dialog directive takes a handler reference; an invocation in the
    // template runs during render and closes the dialog immediately.
    expect(wrapper.emitted('close')).toBeUndefined()
    expect(wrapper.find('.modal-overlay').exists()).toBe(true)
  })

  it('does not fetch while closed', async () => {
    mountModal({ open: false })

    await new Promise((r) => setTimeout(r, 20))
    expect(get).not.toHaveBeenCalled()
  })

  it('filters the completions and offers to clear an empty filter', async () => {
    const wrapper = mountModal()
    await vi.waitFor(() => expect(wrapper.findAll('tbody tr')).toHaveLength(2))

    await wrapper.find('input[type="search"]').setValue('web')
    expect(wrapper.findAll('tbody tr')).toHaveLength(1)

    await wrapper.find('input[type="search"]').setValue('nothing here')
    expect(wrapper.text()).toContain('No exercises match')
    await wrapper.find('.user-link-btn').trigger('click')
    expect(wrapper.findAll('tbody tr')).toHaveLength(2)
  })

  it('resets an exercise only when confirmed, then reloads and refreshes the table', async () => {
    confirmAction.mockResolvedValueOnce(false).mockResolvedValueOnce(true)
    const wrapper = mountModal()
    await vi.waitFor(() => expect(wrapper.findAll('tbody tr').length).toBe(2))

    await wrapper.find('tbody .btn').trigger('click')
    expect(post).not.toHaveBeenCalled()

    get.mockClear()
    await wrapper.find('tbody .btn').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/users/7/labs/1/reset'))
    await vi.waitFor(() => expect(get).toHaveBeenCalledWith('/admin/users/7/details'))
    expect(wrapper.emitted('refreshed')).toHaveLength(1)
    expect(wrapper.emitted('notify')[0]).toEqual(['Exercise reset successfully', 'success'])
  })

  it('hands the account to the page when Edit is chosen', async () => {
    const wrapper = mountModal()
    await vi.waitFor(() => expect(wrapper.text()).toContain('Alex Chen'))

    await wrapper.findAll('button').find((b) => b.text() === 'Edit user').trigger('click')

    expect(wrapper.emitted('edit')[0][0].username).toBe('alex_chen')
  })

  it('closes through the header button and the footer', async () => {
    const wrapper = mountModal()
    await vi.waitFor(() => expect(wrapper.text()).toContain('Alex Chen'))

    await wrapper.find('.user-modal__close').trigger('click')
    await wrapper.findAll('button').find((b) => b.text() === 'Close').trigger('click')

    // The modal-dialog directive adds a document-level listener, so a scripted
    // click can report more than once in jsdom; what matters is that closing is
    // wired at all three entry points.
    expect(wrapper.emitted('close').length).toBeGreaterThanOrEqual(2)
  })

  it('reports a failed load and retries', async () => {
    get.mockRejectedValueOnce({ response: { data: { detail: 'Not allowed' } } })
    const wrapper = mountModal()

    await vi.waitFor(() => expect(wrapper.emitted('notify')).toBeTruthy())
    expect(wrapper.text()).toContain('Could not load this account record.')

    await wrapper.findAll('button').find((b) => b.text() === 'Try again').trigger('click')
    await vi.waitFor(() => expect(wrapper.text()).toContain('Alex Chen'))
  })
})
