import axios from 'axios'

// Create axios instance with default config
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

let refreshInFlight = null

const REFRESH_LOCK_KEY = 'ocr_refresh_lock'
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

// Cross-tab mutex: localStorage is shared, so an owner id that survives a
// read-back is a usable leader election. It keeps two tabs from presenting the
// same rotating refresh token, which the server treats as theft.
async function acquireRefreshLock(timeoutMs = 5000) {
  const owner = `${Date.now()}-${Math.random().toString(36).slice(2)}`
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    let holder = null
    try {
      holder = JSON.parse(localStorage.getItem(REFRESH_LOCK_KEY) || 'null')
    } catch {
      // A malformed lock record is treated as unheld.
    }
    const fresh = holder && Date.now() - Number(holder.ts || 0) < 15000
    if (!fresh) {
      localStorage.setItem(
        REFRESH_LOCK_KEY,
        JSON.stringify({ id: owner, ts: Date.now() })
      )
      let check = null
      try {
        check = JSON.parse(localStorage.getItem(REFRESH_LOCK_KEY) || 'null')
      } catch {
        // Unreadable record: this tab did not win the lock.
      }
      if (check?.id === owner) return owner
    }
    await sleep(100)
  }
  return null
}

function releaseRefreshLock(owner) {
  try {
    const holder = JSON.parse(localStorage.getItem(REFRESH_LOCK_KEY) || 'null')
    if (holder?.id === owner) localStorage.removeItem(REFRESH_LOCK_KEY)
  } catch {
    localStorage.removeItem(REFRESH_LOCK_KEY)
  }
}

async function waitForTokenChange(previousToken, timeoutMs = 5000) {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    const token = localStorage.getItem('token')
    if (token && token !== previousToken) return token
    await sleep(100)
  }
  return null
}

async function refreshAccessToken() {
  const refreshToken = localStorage.getItem('refresh_token')
  if (!refreshToken) throw new Error('no refresh token')
  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      const before = localStorage.getItem('token')
      const lock = await acquireRefreshLock()
      if (!lock) {
        const changed = await waitForTokenChange(before)
        if (changed) return changed
      }
      try {
        const current = localStorage.getItem('token')
        const currentRefresh = localStorage.getItem('refresh_token')
        if (current && current !== before) return current
        if (!currentRefresh) throw new Error('no refresh token')
        const { data } = await axios.post('/api/auth/refresh', {
          refresh_token: currentRefresh,
        })
        localStorage.setItem('token', data.access_token)
        if (data.refresh_token) localStorage.setItem('refresh_token', data.refresh_token)
        return data.access_token
      } catch (error) {
        // A second tab may have rotated the token while this request was in
        // flight. If storage now holds a different, usable token, adopt it
        // instead of signing the whole browser out.
        const currentRefresh = localStorage.getItem('refresh_token')
        const currentToken = localStorage.getItem('token')
        if (currentToken && currentRefresh && currentRefresh !== refreshToken) {
          return currentToken
        }
        throw error
      } finally {
        if (lock) releaseRefreshLock(lock)
      }
    })().finally(() => {
      refreshInFlight = null
    })
  }
  return refreshInFlight
}

export function clearSession() {
  ;['token', 'refresh_token', 'user', 'ocr_impersonation_active', 'ocr_refresh_lock'].forEach(
    (key) => localStorage.removeItem(key)
  )
  ;['ocr_impersonating', 'ocr_original_session', 'ocr_imp_meta'].forEach((key) =>
    sessionStorage.removeItem(key)
  )
}

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const url = String(error.config?.url || '')
    const onLogin = window.location.pathname === '/login'
    const status = error.response?.status
    if (status === 403 && error.response?.headers?.['x-mfa-enrollment-required']) {
      if (!url.includes('/auth/wiki-cookie') && !window.location.pathname.startsWith('/profile')) {
        window.location.href = '/profile?tab=security&mfa=required'
      }
      return Promise.reject(error)
    }
    if (status === 403 && error.response?.headers?.['x-reauth-required']) {
      window.dispatchEvent(
        new CustomEvent('ocr:reauth-required', {
          detail: { purpose: error.response.headers['x-reauth-purpose'] || '' },
        })
      )
      return Promise.reject(error)
    }
    // A wiki-cookie probe is best-effort and must never trigger a redirect.
    // Nor should a 401 on the login page reload it (bad password, expired
    // stale token, or the wiki probe): both would cause a reload loop.
    if (status === 401 && !url.includes('/auth/wiki-cookie') && !onLogin) {
      const imp = sessionStorage.getItem('ocr_impersonating') === 'true'
      if (imp) {
        let saved = {}
        try {
          saved = JSON.parse(sessionStorage.getItem('ocr_original_session') || '{}')
        } catch {
          // Malformed impersonation state must not block the redirect; the
          // empty object above is the safe fallback.
        }
        if (saved.token) {
          localStorage.setItem('token', saved.token)
          if (saved.refresh_token) localStorage.setItem('refresh_token', saved.refresh_token)
          if (saved.user) localStorage.setItem('user', saved.user)
        }
        sessionStorage.removeItem('ocr_impersonating')
        sessionStorage.removeItem('ocr_original_session')
        sessionStorage.removeItem('ocr_imp_meta')
        localStorage.removeItem('ocr_impersonation_active')
        window.location.href = '/dashboard'
        return Promise.reject(error)
      }

      // If another tab already rotated the token, retry with the token that is
      // in storage now rather than competing for a refresh.
      const sentToken = String(error.config?.headers?.Authorization || '').replace(/^Bearer /, '')
      const storedToken = localStorage.getItem('token')
      if (
        !error.config?._authSynced &&
        storedToken &&
        sentToken &&
        storedToken !== sentToken
      ) {
        error.config._authSynced = true
        error.config.headers = error.config.headers || {}
        error.config.headers.Authorization = `Bearer ${storedToken}`
        try {
          return await api(error.config)
        } catch (retryError) {
          error = retryError
        }
      }

      // One refresh attempt per request. The refresh endpoint itself is
      // excluded so a rejected refresh cannot recurse.
      if (
        !error.config?._retry &&
        !url.includes('/auth/refresh') &&
        !url.includes('/auth/login') &&
        localStorage.getItem('refresh_token')
      ) {
        error.config._retry = true
        try {
          const accessToken = await refreshAccessToken()
          error.config.headers = error.config.headers || {}
          error.config.headers.Authorization = `Bearer ${accessToken}`
          return api(error.config)
        } catch {
          clearSession()
        }
      } else {
        clearSession()
      }
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
