/**
 * Composable for managing "View As" impersonation sessions.
 *
 * Stores original session in sessionStorage so it survives page refreshes
 * but is cleared when the tab closes.
 */

import { ref, computed } from 'vue'
import { applyPrivacyDefaultForRole } from './usePrivacy'

const ORIGINAL_SESSION_KEY = 'ocr_original_session'
const IMPERSONATION_KEY = 'ocr_impersonating'

// Reactive state (module-level singleton)
const impersonating = ref(
  sessionStorage.getItem(IMPERSONATION_KEY) === 'true'
)
const impersonationMeta = ref(
  JSON.parse(sessionStorage.getItem('ocr_imp_meta') || 'null')
)

export function useImpersonation() {
  const isImpersonating = computed(() => impersonating.value)

  /**
   * Start impersonation: save current session, swap in impersonation token.
   * @param {string} token - Impersonation JWT
   * @param {object} impUser - Impersonated user object
   * @param {object} originalUser - Original user object
   * @param {string} mode - "user" | "role_course" | "role_global"
   * @param {number|null} courseId
   * @param {string|null} courseName
   */
  function startImpersonation(token, impUser, originalUser, mode, courseId = null, courseName = null) {
    // Save current real session. The refresh token is part of it: without it a
    // 401 during impersonation restores a token that cannot be refreshed.
    const original = {
      token: localStorage.getItem('token'),
      refresh_token: localStorage.getItem('refresh_token'),
      user: localStorage.getItem('user'),
      returnPath: window.location.pathname + window.location.search,
    }
    sessionStorage.setItem(ORIGINAL_SESSION_KEY, JSON.stringify(original))

    // Swap in impersonation session
    localStorage.setItem('token', token)
    localStorage.removeItem('refresh_token')
    localStorage.setItem('user', JSON.stringify(impUser))

    // Set impersonation flag and metadata
    sessionStorage.setItem(IMPERSONATION_KEY, 'true')
    // A sibling tab cannot read this tab's sessionStorage, so mark the shared
    // storage as impersonated. A new tab that lacks the session flag must not
    // silently act as the impersonated user.
    localStorage.setItem('ocr_impersonation_active', '1')
    const meta = {
      originalUser,
      impersonatedUser: impUser,
      mode,
      courseId,
      courseName,
    }
    sessionStorage.setItem('ocr_imp_meta', JSON.stringify(meta))

    // Update reactive state
    impersonating.value = true
    impersonationMeta.value = meta

    // Trigger App.vue reactivity
    if (window.__updateAuthState) window.__updateAuthState()
  }

  /**
   * Exit impersonation: restore the original session.
   * Optionally accepts a fresh token from the exit endpoint.
   */
  async function exitImpersonation(router) {
    const currentToken = localStorage.getItem('token')
    let exitFailed = false

    // Call exit endpoint to get a fresh token for original user
    try {
      const res = await fetch('/api/auth/impersonate/exit', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${currentToken}`,
          'Content-Type': 'application/json',
        },
      })

      if (res.ok) {
        const data = await res.json()
        localStorage.setItem('token', data.access_token)
        if (data.refresh_token) localStorage.setItem('refresh_token', data.refresh_token)
        localStorage.setItem('user', JSON.stringify(data.user))
        applyPrivacyDefaultForRole(data.user?.role)
      } else {
        exitFailed = true
      }
    } catch {
      exitFailed = true
    }

    // Get the return path before clearing
    const saved = JSON.parse(sessionStorage.getItem(ORIGINAL_SESSION_KEY) || '{}')
    const returnPath = saved.returnPath || '/dashboard'

    // Clean up impersonation state
    resetImpersonation()

    if (exitFailed) {
      // A failed exit must not quietly restore the admin session: that hides a
      // broken logout and leaves credentials in storage. Force a clean sign-in.
      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
      if (window.__updateAuthState) window.__updateAuthState()
      if (router) router.push('/login')
      return
    }

    // Trigger App.vue reactivity
    if (window.__updateAuthState) window.__updateAuthState()

    // Navigate back
    if (router) {
      router.push(returnPath)
    }
  }

  /**
   * Drop the impersonation state and its storage keys. Called on exit and on a
   * local sign-out: clearSession() removes the storage keys, but without
   * resetting the module-level refs the "Viewing as" banner and the app-root
   * offset survive on the login screen until a full reload.
   */
  function resetImpersonation() {
    sessionStorage.removeItem(ORIGINAL_SESSION_KEY)
    sessionStorage.removeItem(IMPERSONATION_KEY)
    sessionStorage.removeItem('ocr_imp_meta')
    localStorage.removeItem('ocr_impersonation_active')
    impersonating.value = false
    impersonationMeta.value = null
  }

  /**
   * Check if a 403 response is an impersonation block.
   * Useful in API call error handlers to show a toast.
   */
  function isImpersonationBlock(response) {
    return response?.status === 403 && response?.headers?.get('X-Impersonating') === 'true'
  }

  return {
    isImpersonating,
    impersonationMeta,
    startImpersonation,
    exitImpersonation,
    resetImpersonation,
    isImpersonationBlock,
  }
}
