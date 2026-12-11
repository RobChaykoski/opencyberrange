// Turn a FastAPI error body into one sentence an operator can act on.

export function parseApiError(error, fallback = 'An error occurred') {
  const detail = error?.response?.data?.detail
  if (!detail) return fallback
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((err) => {
        const field = err.loc?.slice(-1)[0] || 'field'
        const label = field.replace(/_/g, ' ')
        return `${label.charAt(0).toUpperCase() + label.slice(1)}: ${err.msg}`
      })
      .join('. ')
  }
  return fallback
}
