import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { get, put } = vi.hoisted(() => ({ get: vi.fn(), put: vi.fn() }))
vi.mock('../../api/axios', () => ({ default: { get, put } }))

import NotificationPreferencesPanel from '../NotificationPreferencesPanel.vue'

const BASE_SETTINGS = {
  email_notifications: false,
  login_notifications: true,
  email_consent_version: '2026-12',
  email_consent_updated_at: '2026-12-26T10:00:00Z',
  notification_prefs: {
    start_here_dismissed_v1: true,
    flag_celebration: 'off',
  },
}

let serverState

function mockServer(initial = {}) {
  serverState = {
    ...BASE_SETTINGS,
    ...initial,
    notification_prefs: {
      ...BASE_SETTINGS.notification_prefs,
      ...(initial.notification_prefs || {}),
    },
  }
  get.mockImplementation(() => Promise.resolve({ data: { ...serverState } }))
  put.mockImplementation((url, body) => {
    if (body.email_notifications !== undefined) {
      serverState = {
        ...serverState,
        email_notifications: body.email_notifications,
        email_consent_updated_at: '2026-12-26T11:00:00Z',
      }
    }
    if (body.login_notifications !== undefined) {
      serverState = { ...serverState, login_notifications: body.login_notifications }
    }
    if (body.notification_prefs !== undefined) {
      serverState = { ...serverState, notification_prefs: body.notification_prefs }
    }
    return Promise.resolve({ data: { message: 'Settings updated' } })
  })
}

describe('NotificationPreferencesPanel', () => {
  beforeEach(() => {
    get.mockReset()
    put.mockReset()
    mockServer()
  })

  it('shows descriptions and can turn email notifications on and off', async () => {
    const wrapper = mount(NotificationPreferencesPanel)
    await flushPromises()
    expect(wrapper.text()).toContain('Notifications and highlights')
    expect(wrapper.text()).toContain('Email updates')
    expect(wrapper.text()).toContain('Dashboard highlights')
    expect(wrapper.text()).toContain('You can hide an individual card')

    const boxes = wrapper.findAll('input[type="checkbox"]')
    expect(boxes).toHaveLength(3)
    await boxes[0].setValue(true)
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/auth/settings', { email_notifications: true })
    expect(wrapper.text()).toContain('Email updates are on.')

    put.mockClear()
    await wrapper.findAll('input[type="checkbox"]')[0].setValue(false)
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/auth/settings', { email_notifications: false })
    expect(wrapper.text()).toContain('Email updates are off.')
  })

  it('turns new sign-in alerts off and back on with state values', async () => {
    const wrapper = mount(NotificationPreferencesPanel)
    await flushPromises()
    const boxes = wrapper.findAll('input[type="checkbox"]')
    expect(boxes[1].element.checked).toBe(true)
    await boxes[1].setValue(false)
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/auth/settings', { login_notifications: false })
    expect(wrapper.text()).toContain('New sign-in alerts are off.')

    await wrapper.findAll('input[type="checkbox"]')[1].setValue(true)
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/auth/settings', { login_notifications: true })
    expect(wrapper.text()).toContain('New sign-in alerts are on.')
  })

  it('re-enables hidden dashboard highlights and clears dismissed flags while keeping other prefs', async () => {
    const wrapper = mount(NotificationPreferencesPanel)
    await flushPromises()
    expect(wrapper.text()).toContain('Some dashboard highlights are individually hidden.')
    const reset = wrapper.findAll('button').find((button) => button.text().includes('Show hidden tips again'))
    expect(reset).toBeTruthy()
    await reset.trigger('click')
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/auth/settings', {
      notification_prefs: { flag_celebration: 'off', dashboard_highlights: true },
    })
    expect(wrapper.text()).toContain('Dashboard highlights are on again.')
    expect(wrapper.text()).not.toContain('Some dashboard highlights are individually hidden.')
  })

  it('turns dashboard highlights off and back on', async () => {
    const wrapper = mount(NotificationPreferencesPanel)
    await flushPromises()
    const boxes = wrapper.findAll('input[type="checkbox"]')
    await boxes[2].setValue(false)
    await flushPromises()
    expect(put).toHaveBeenLastCalledWith('/auth/settings', {
      notification_prefs: {
        start_here_dismissed_v1: true,
        flag_celebration: 'off',
        dashboard_highlights: false,
      },
    })
    expect(wrapper.text()).toContain('Dashboard highlights are off.')

    await wrapper.findAll('input[type="checkbox"]')[2].setValue(true)
    await flushPromises()
    expect(put).toHaveBeenLastCalledWith('/auth/settings', {
      notification_prefs: { flag_celebration: 'off', dashboard_highlights: true },
    })
  })

  it('reverts the checkbox and shows an error when saving fails', async () => {
    put.mockRejectedValue(new Error('offline'))
    const wrapper = mount(NotificationPreferencesPanel)
    await flushPromises()
    const boxes = wrapper.findAll('input[type="checkbox"]')
    await boxes[0].setValue(true)
    await flushPromises()
    expect(wrapper.findAll('input[type="checkbox"]')[0].element.checked).toBe(false)
    expect(wrapper.text()).toContain('Could not save your email preference.')
  })
})
