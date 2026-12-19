import { describe, expect, it } from 'vitest'

import { buildSettingsPayload } from '../settingsPayload'

const allSettings = {
  guest_lab_allowlist: {
    key: 'guest_lab_allowlist',
    value: '',
    category: 'guest',
  },
  guest_access_enabled: {
    key: 'guest_access_enabled',
    value: 'false',
    category: 'guest',
  },
  deployment_mode: {
    key: 'deployment_mode',
    value: 'development',
    category: 'security',
  },
  data_collection_mode: {
    key: 'data_collection_mode',
    value: 'sample',
    category: 'security',
  },
  mail_password: {
    key: 'mail_password',
    value: '••••••••',
    category: 'email',
    is_secret: true,
  },
  setup_complete: {
    key: 'setup_complete',
    value: 'false',
    category: 'general',
  },
}

describe('buildSettingsPayload', () => {
  it('sends only changed editable settings', () => {
    const payload = buildSettingsPayload(
      allSettings,
      {
        guest_lab_allowlist: 'web-1-1-basics',
        guest_access_enabled: 'false',
        deployment_mode: 'development',
        data_collection_mode: 'sample',
        mail_password: '••••••••',
        setup_complete: 'false',
      },
      new Set(['setup_complete']),
    )
    expect(payload).toEqual({
      guest_lab_allowlist: 'web-1-1-basics',
    })
  })

  it('never sends phase-locked keys even if their edit differs', () => {
    const payload = buildSettingsPayload(
      allSettings,
      {
        deployment_mode: 'production',
        data_collection_mode: 'production',
      },
    )
    expect(payload).toEqual({})
  })

  it('skips hidden keys and allows clearing a setting', () => {
    const payload = buildSettingsPayload(
      {
        ...allSettings,
        guest_lab_allowlist: {
          ...allSettings.guest_lab_allowlist,
          value: 'web-1-1-basics',
        },
      },
      {
        guest_lab_allowlist: '',
        setup_complete: 'true',
      },
      ['setup_complete'],
    )
    expect(payload).toEqual({ guest_lab_allowlist: '' })
  })
})
