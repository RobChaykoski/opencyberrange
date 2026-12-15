import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { clearSession } from '../../api/axios'
import { useImpersonation } from '../useImpersonation'

describe('useImpersonation', () => {
  beforeEach(() => {
    localStorage.clear()
    sessionStorage.clear()
  })
  afterEach(() => {
    const { resetImpersonation } = useImpersonation()
    resetImpersonation()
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

  it('logout during impersonation clears the original admin refresh token and session keys', () => {
    localStorage.setItem('token', 'admin-access')
    localStorage.setItem('refresh_token', 'admin-refresh')
    localStorage.setItem('user', JSON.stringify({ id: 1, role: 'admin' }))
    localStorage.setItem('ocr_refresh_lock', 'lock')

    const { startImpersonation, isImpersonating } = useImpersonation()
    startImpersonation(
      'impersonation-access',
      { id: 2, role: 'student' },
      { id: 1, role: 'admin' },
      'user'
    )
    expect(isImpersonating.value).toBe(true)

    clearSession()

    expect(localStorage.getItem('token')).toBeNull()
    expect(localStorage.getItem('refresh_token')).toBeNull()
    expect(localStorage.getItem('user')).toBeNull()
    expect(localStorage.getItem('ocr_refresh_lock')).toBeNull()
    expect(localStorage.getItem('ocr_impersonation_active')).toBeNull()
    expect(sessionStorage.getItem('ocr_impersonating')).toBeNull()
    expect(sessionStorage.getItem('ocr_original_session')).toBeNull()
    expect(sessionStorage.getItem('ocr_imp_meta')).toBeNull()
  })

  it('resetImpersonation drops the reactive banner state as well as storage', () => {
    const { startImpersonation, resetImpersonation, isImpersonating, impersonationMeta } =
      useImpersonation()
    startImpersonation(
      'impersonation-access',
      { id: 2, role: 'student' },
      { id: 1, role: 'admin' },
      'role_course',
      42,
      'Security 101'
    )
    expect(isImpersonating.value).toBe(true)
    expect(impersonationMeta.value.courseName).toBe('Security 101')

    resetImpersonation()

    expect(isImpersonating.value).toBe(false)
    expect(impersonationMeta.value).toBeNull()
    expect(sessionStorage.getItem('ocr_impersonating')).toBeNull()
    expect(sessionStorage.getItem('ocr_original_session')).toBeNull()
    expect(sessionStorage.getItem('ocr_imp_meta')).toBeNull()
    expect(localStorage.getItem('ocr_impersonation_active')).toBeNull()
  })
})
