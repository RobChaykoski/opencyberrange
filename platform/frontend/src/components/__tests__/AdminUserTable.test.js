import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { beforeEach, describe, expect, it } from 'vitest'

import AdminUserTable from '../AdminUserTable.vue'

const makeUser = (overrides = {}) => ({
  id: 1,
  username: 'ada',
  email: 'ada@example.org',
  role: 'student',
  is_active: true,
  is_approved: true,
  is_locked: false,
  vpn_registered: true,
  last_login_at: '2026-12-09T10:00:00Z',
  created_at: '2026-01-01T00:00:00Z',
  ...overrides,
})

const mountTable = (users) => mount(AdminUserTable, { props: { users } })

beforeEach(() => {
  sessionStorage.clear()
})

describe('AdminUserTable', () => {
  it('shows a row per user with role and status labels', () => {
    const wrapper = mountTable([
      makeUser({ id: 1, username: 'ada' }),
      makeUser({ id: 2, username: 'grace', role: 'instructor', is_locked: true }),
    ])

    const rows = wrapper.findAll('tbody tr')
    expect(rows).toHaveLength(2)
    expect(rows[0].text()).toContain('ada')
    expect(rows[0].text()).toContain('Student')
    expect(rows[0].text()).toContain('Active')
    expect(rows[1].text()).toContain('Instructor')
    expect(rows[1].text()).toContain('Locked')
    expect(wrapper.text()).toContain('Showing 1–2 of 2 users')
  })

  it('filters by search and reports the filtered count', async () => {
    const wrapper = mountTable([
      makeUser({ id: 1, username: 'ada' }),
      makeUser({ id: 2, username: 'grace' }),
    ])

    await wrapper.get('#admin-user-search').setValue('grace')

    const rows = wrapper.findAll('tbody tr')
    expect(rows).toHaveLength(1)
    expect(rows[0].text()).toContain('grace')
    expect(wrapper.text()).toContain('(filtered)')
    expect(wrapper.text()).toContain('Showing 1–1 of 1 user')
  })

  it('filters by status and clears back to everything', async () => {
    const wrapper = mountTable([
      makeUser({ id: 1, username: 'ada' }),
      makeUser({ id: 2, username: 'grace', is_locked: true }),
    ])

    await wrapper.findAll('select')[0].setValue('locked')
    expect(wrapper.findAll('tbody tr')).toHaveLength(1)
    expect(wrapper.text()).toContain('grace')

    const clear = wrapper.findAll('button').find((b) => b.text() === 'Clear filters')
    await clear.trigger('click')
    expect(wrapper.findAll('tbody tr')).toHaveLength(2)
    expect(wrapper.find('.results-count').text()).not.toContain('(filtered)')
  })

  it('sorts accounts needing attention first', () => {
    const wrapper = mountTable([
      makeUser({ id: 1, username: 'zed', is_approved: true, role: 'student' }),
      makeUser({ id: 2, username: 'abe', is_approved: false }),
    ])

    const firstRow = wrapper.findAll('tbody tr')[0]
    expect(firstRow.text()).toContain('abe')
    expect(firstRow.text()).toContain('Pending')
  })

  it('emits the action the operator chose', async () => {
    const user = makeUser({ id: 7, username: 'ada', is_locked: true, is_approved: false })
    const wrapper = mountTable([user])

    const byLabel = (label) => wrapper.get(`[aria-label="${label}"]`)
    await byLabel('View details').trigger('click')
    await byLabel('Unlock account').trigger('click')
    await byLabel('Approve account').trigger('click')
    await byLabel('Edit user').trigger('click')
    await byLabel('Disable account').trigger('click')
    await byLabel('Delete account').trigger('click')

    expect(wrapper.emitted('view')).toEqual([[7]])
    expect(wrapper.emitted('unlock')).toEqual([[7]])
    expect(wrapper.emitted('approve')).toEqual([[7]])
    expect(wrapper.emitted('edit')[0][0]).toMatchObject({ id: 7 })
    expect(wrapper.emitted('toggle-active')[0][0]).toMatchObject({ id: 7 })
    expect(wrapper.emitted('delete')).toEqual([[7]])
  })

  it('paginates at twenty-five rows', async () => {
    const users = Array.from({ length: 30 }, (_, i) => makeUser({ id: i + 1, username: `user${i + 1}` }))
    const wrapper = mountTable(users)

    expect(wrapper.findAll('tbody tr')).toHaveLength(25)
    expect(wrapper.get('.pagination__status').text()).toBe('Page 1 of 2')

    const next = wrapper.findAll('button').find((b) => b.text() === 'Next')
    await next.trigger('click')
    expect(wrapper.findAll('tbody tr')).toHaveLength(5)
    expect(wrapper.get('.pagination__status').text()).toBe('Page 2 of 2')
  })

  it('empties to a helpful message when nothing matches', async () => {
    const wrapper = mountTable([makeUser()])

    await wrapper.get('#admin-user-search').setValue('nobody')

    const row = wrapper.get('tbody tr')
    expect(row.text()).toContain('No users match the current filters.')
    expect(row.find('.link-button').exists()).toBe(true)
  })

  it('exposes setSearch and setStatus for the parent panels', async () => {
    const wrapper = mountTable([
      makeUser({ id: 1, username: 'ada', email: 'ada@example.org' }),
      makeUser({ id: 2, username: 'grace', email: 'grace@example.org', is_locked: true }),
    ])

    wrapper.vm.setStatus('locked')
    await nextTick()
    expect(wrapper.findAll('tbody tr')).toHaveLength(1)

    wrapper.vm.setSearch('ada')
    await nextTick()
    expect(wrapper.get('tbody tr').text()).toContain('No users match the current filters.')

    wrapper.vm.setSearch('grace')
    await nextTick()
    expect(wrapper.findAll('tbody tr')).toHaveLength(1)
    expect(wrapper.text()).toContain('grace')
  })

  it('keeps the view state across a remount', async () => {
    const users = [makeUser({ id: 1, username: 'ada' }), makeUser({ id: 2, username: 'grace' })]
    const first = mountTable(users)
    await first.get('#admin-user-search').setValue('grace')
    first.unmount()

    const second = mountTable(users)
    expect(second.get('#admin-user-search').element.value).toBe('grace')
    expect(second.findAll('tbody tr')).toHaveLength(1)
  })
})
