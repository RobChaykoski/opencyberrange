import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminUserEditModal from '../AdminUserEditModal.vue'

const put = vi.fn().mockResolvedValue({ data: {} })
const post = vi.fn().mockResolvedValue({ data: { message: 'Password reset' } })

vi.mock('../../api/axios', () => ({
  default: {
    put: (...args) => put(...args),
    post: (...args) => post(...args),
  },
}))

const user = () => ({
  id: 7,
  username: 'ada',
  email: 'ada@example.org',
  first_name: 'Ada',
  last_name: 'Lovelace',
  role: 'student',
  is_active: true,
  is_approved: true,
  must_change_password: false,
  age_band: '18_plus',
  parental_consent_reference: '',
})

const mountModal = (props = {}) =>
  mount(AdminUserEditModal, {
    props: { open: true, user: user(), ...props },
    attachTo: document.body,
    global: { stubs: { teleport: true }, directives: { 'modal-dialog': {} } },
  })

beforeEach(() => {
  put.mockClear()
  post.mockClear()
  sessionStorage.clear()
  localStorage.clear()
})

describe('AdminUserEditModal', () => {
  it('shows the account and pre-fills the form', () => {
    const wrapper = mountModal()

    expect(wrapper.get('#edit-user-title').text()).toContain('Ada Lovelace')
    expect(wrapper.get('#edit-username').element.value).toBe('ada')
    expect(wrapper.get('#edit-email').element.value).toBe('ada@example.org')
    expect(wrapper.get('#edit-role').element.value).toBe('student')
    wrapper.unmount()
  })

  it('closes without saving', async () => {
    const wrapper = mountModal()
    await wrapper.get('[aria-label="Close edit user"]').trigger('click')
    expect(wrapper.emitted('close')).toHaveLength(1)
    expect(put).not.toHaveBeenCalled()
    wrapper.unmount()
  })

  it('saves only the fields that changed', async () => {
    const wrapper = mountModal()
    await wrapper.get('#edit-first-name').setValue('Augusta')
    await wrapper.get('form').trigger('submit')

    await vi.waitFor(() => expect(put).toHaveBeenCalled())
    const [url, payload] = put.mock.calls[0]
    expect(url).toBe('/admin/users/7')
    expect(payload).toEqual({ first_name: 'Augusta' })
    expect(wrapper.emitted('saved')).toHaveLength(1)
    expect(wrapper.emitted('notify')[0][0]).toContain('updated')
    wrapper.unmount()
  })

  it('rejects a malformed email before calling the API', async () => {
    const wrapper = mountModal()
    await wrapper.get('#edit-email').setValue('not-an-email')
    await wrapper.get('form').trigger('submit')
    await wrapper.vm.$nextTick()

    expect(put).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('Invalid email format')
    wrapper.unmount()
  })

  it('requires a consent reference for an under-13 account', async () => {
    const wrapper = mountModal()
    await wrapper.get('#edit-age-band').setValue('under_13')
    await wrapper.get('form').trigger('submit')
    await wrapper.vm.$nextTick()

    expect(put).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('parental or guardian consent reference')
    wrapper.unmount()
  })

  it('refuses a password reset until the username and admin password are given', async () => {
    const wrapper = mountModal()
    const openReset = wrapper.findAll('button').find((b) => b.text().trim() === 'Reset password')
    await openReset.trigger('click')
    await wrapper.vm.$nextTick()

    const submit = wrapper.findAll('button').find((b) => b.text().trim() === 'Reset password')
    await submit.trigger('click')
    await wrapper.vm.$nextTick()

    expect(post).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('exactly to confirm')
    expect(wrapper.text()).toContain('admin password to re-authenticate')
    wrapper.unmount()
  })

  it('hides the privileged reset for your own account', async () => {
    localStorage.setItem('user', JSON.stringify({ id: 7 }))
    const wrapper = mountModal()

    expect(wrapper.text()).toContain('Profile')
    expect(wrapper.text()).toContain('Security')
    expect(wrapper.text()).not.toContain('Reset password')
    wrapper.unmount()
  })
})
