import { describe, expect, it } from 'vitest'

import { parseApiError } from '../apiErrors'

function apiError(status, detail) {
  return { response: { status, data: { detail } } }
}

describe('parseApiError', () => {
  it('keeps a specific detail and adds status guidance', () => {
    const message = parseApiError(apiError(403, 'Instructor access required'), 'Failed')
    expect(message).toBe(
      'Instructor access required. You do not have permission for this action. Ask your instructor or administrator if you need access.'
    )
  })

  it('turns validation errors into field-level guidance', () => {
    const message = parseApiError(
      apiError(422, [{ loc: ['body', 'email'], msg: 'value is not a valid email address' }]),
      'Failed'
    )
    expect(message).toContain('Email: value is not a valid email address')
    expect(message).toContain('Check the highlighted fields and try again.')
  })

  it('maps expired sessions and credentials to recovery steps without repeating them', () => {
    expect(parseApiError(apiError(401, 'Not authenticated'), 'Failed')).toBe(
      'Not authenticated. Sign in again, then retry.'
    )
    const credentialMessage = parseApiError(
      apiError(400, 'Incorrect username or password. Check your username and password, then try again.'),
      'Login failed'
    )
    expect(credentialMessage).toBe(
      'Incorrect username or password. Check your username and password, then try again.'
    )
  })

  it('gives network recovery guidance when there is no response', () => {
    expect(parseApiError(new Error('Network Error'), 'Could not load the page')).toBe(
      'Could not load the page. Check your connection and try again.'
    )
  })

  it('falls back to status guidance for server failures without a detail', () => {
    expect(parseApiError(apiError(503, ''), 'Could not save')).toBe(
      'Could not save. The service is busy or starting. Try again shortly.'
    )
  })
})
