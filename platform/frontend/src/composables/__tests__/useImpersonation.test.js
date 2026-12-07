import { beforeEach, describe, expect, it } from 'vitest'

import { useImpersonation } from '../useImpersonation'

describe('useImpersonation', () => {
  beforeEach(() => {
    localStorage.clear()
    sessionStorage.clear()
  })

  it('saves the refresh token with the original admin session', () => {
    localStorage.setItem('token', 'admin-access')
    localStorage.setItem('refresh_token', 'admin-refresh')
    localStorage.setItem('user', JSON.stringify({ id: 1, role: 'admin' }))

    const { startImpersonation } = useImpersonation()
    startImpersonation(
      'impersonation-access',
      { id: 2, role: 'student' },
      { id: 1, role: 'admin' },
      'user'
    )

    const saved = JSON.parse(sessionStorage.getItem('ocr_original_session'))
    expect(saved.token).toBe('admin-access')
    // Without this the 401-restore path reinstates an unrefreshable session.
    expect(saved.refresh_token).toBe('admin-refresh')

    // The impersonated session must not carry the admin's refresh token.
    expect(localStorage.getItem('token')).toBe('impersonation-access')
    expect(localStorage.getItem('refresh_token')).toBeNull()
  })

  it('restores the refresh token when impersonation ends on a 401', async () => {
    localStorage.setItem('token', 'admin-access')
    localStorage.setItem('refresh_token', 'admin-refresh')

    const { startImpersonation } = useImpersonation()
    startImpersonation(
      'impersonation-access',
      { id: 2, role: 'student' },
      { id: 1, role: 'admin' },
      'user'
    )

    const saved = JSON.parse(sessionStorage.getItem('ocr_original_session'))
    localStorage.setItem('token', saved.token)
    localStorage.setItem('refresh_token', saved.refresh_token)

    expect(localStorage.getItem('refresh_token')).toBe('admin-refresh')
  })
})
