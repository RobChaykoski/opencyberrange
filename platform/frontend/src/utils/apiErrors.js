// Turn a FastAPI error body into a message that tells the user what to do next.

export const STATUS_GUIDANCE = {
  400: 'Check the values and try again.',
  401: 'Your session may have expired. Sign in again and retry.',
  403: 'You do not have permission for this action. Ask your instructor or administrator if you need access.',
  404: 'The item could not be found. Refresh the page and try again.',
  409: 'The item changed or conflicts with the current state. Refresh the page, then try again.',
  422: 'Check the highlighted fields and try again.',
  429: 'Too many attempts. Wait a moment, then try again.',
  500: 'The server could not complete the request. Try again; if it continues, report what you were doing.',
  502: 'The service is temporarily unavailable. Wait a moment, then retry.',
  503: 'The service is busy or starting. Try again shortly.',
  504: 'The request timed out. Wait a moment, then try again.',
}

const DETAIL_GUIDANCE = [
  [/invalid credentials|incorrect username or password/i, 'Check your username and password, then try again.'],
  [/not authenticated|session.*expired|token.*(expired|invalid)|could not validate credentials/i, 'Sign in again, then retry.'],
  [/active lab sessions/i, 'Finish or stop active lab sessions, or try again during a maintenance window.'],
  [/already exists|duplicate/i, 'Use a different value, or refresh the page to see the existing item.'],
  [/not found/i, 'Refresh the page; if the item is still missing, ask your instructor or administrator.'],
  [/rate limit|too many/i, 'Wait a moment, then try again.'],
]

function detailText(detail) {
  if (!detail) return ''
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((err) => {
        const field = err?.loc?.slice(-1)[0] || 'field'
        const label = String(field).replace(/_/g, ' ')
        const message = err?.msg || 'is invalid'
        return `${label.charAt(0).toUpperCase() + label.slice(1)}: ${message}`
      })
      .join('. ')
  }
  return ''
}

function detailGuidance(detail, status) {
  for (const [pattern, guidance] of DETAIL_GUIDANCE) {
    if (pattern.test(detail)) return guidance
  }
  return STATUS_GUIDANCE[status] || ''
}

function joinGuidance(message, guidance) {
  if (!guidance) return message
  if (message.toLowerCase().includes(guidance.toLowerCase())) return message
  const base = String(message).trim()
  const sep = /[.!?]$/.test(base) ? ' ' : '. '
  return `${base}${sep}${guidance}`
}

export function parseApiError(error, fallback = 'Something went wrong') {
  const status = error?.response?.status
  const detail = detailText(error?.response?.data?.detail)
  if (detail) {
    return joinGuidance(detail, detailGuidance(detail, status))
  }
  const guidance = status
    ? (STATUS_GUIDANCE[status] || 'Try again, or report the action and time if it keeps happening.')
    : 'Check your connection and try again.'
  return joinGuidance(fallback, guidance)
}
