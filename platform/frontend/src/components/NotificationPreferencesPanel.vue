<template>
  <section class="notification-panel" aria-labelledby="notification-panel-title">
    <header class="notification-panel__head">
      <p class="notification-panel__eyebrow">Your choices</p>
      <h2 id="notification-panel-title" class="section-title">Notifications and highlights</h2>
      <p class="notification-panel__lead">
        Change these settings at any time. Turning something off never closes your
        account or stops essential security and service notices required to operate it.
      </p>
    </header>

    <p v-if="loading" class="notification-panel__state" role="status">Loading notification preferences...</p>
    <p v-else-if="loadError" class="error-message" role="alert">{{ loadError }}</p>

    <template v-else>
      <div class="notification-row">
        <div class="notification-row__copy">
          <h3>Email updates</h3>
          <p>
            Optional emails about your learning activity, such as progress and
            account updates. This is off by default. Essential security and service
            messages may still be sent when required to operate your account.
          </p>
          <p v-if="emailUpdatedAt" class="notification-row__meta">
            Consent preference updated {{ formatDate(emailUpdatedAt) }}
            <template v-if="emailConsentVersion"> &middot; version {{ emailConsentVersion }}</template>
          </p>
        </div>
        <label class="notification-toggle" for="notification-email-updates">

          <input

            id="notification-email-updates"
            v-model="emailNotifications"
            type="checkbox"
            :disabled="saving === 'email'"
            :aria-label="`Email updates: ${emailNotifications ? 'On' : 'Off'}`"
            @change="saveEmail"
            />

          <span>{{ emailNotifications ? 'On' : 'Off' }}</span>

        </label>
      </div>

      <div class="notification-row">
        <div class="notification-row__copy">
          <h3>New sign-in alerts</h3>
          <p>
            Record a security notification when your account signs in from a new IP
            address. Email delivery depends on the deployment's mail configuration;
            the event is also kept in your security activity.
          </p>
        </div>
        <label class="notification-toggle" for="notification-login-alerts">

          <input

            id="notification-login-alerts"
            v-model="loginNotifications"
            type="checkbox"
            :disabled="saving === 'login'"
            :aria-label="`New sign-in alerts: ${loginNotifications ? 'On' : 'Off'}`"
            @change="saveLogin"
            />

          <span>{{ loginNotifications ? 'On' : 'Off' }}</span>

        </label>
      </div>

      <div class="notification-row">
        <div class="notification-row__copy">
          <h3>Dashboard highlights</h3>
          <p>
            Show short Start here and first-completion cards that point out
            workbooks, your evidence record, and Cyber DNA. You can hide an
            individual card from the dashboard; turn this on again to bring hidden
            highlights back.
          </p>
          <p v-if="individualHighlightHidden" class="notification-row__meta">
            Some dashboard highlights are individually hidden.
          </p>
        </div>
        <div class="notification-row__actions">
          <label class="notification-toggle" for="notification-dashboard-highlights">

            <input

              id="notification-dashboard-highlights"
              v-model="dashboardHighlights"
              type="checkbox"
              :disabled="saving === 'highlights'"
              :aria-label="`Dashboard highlights: ${dashboardHighlights ? 'On' : 'Off'}`"
              @change="saveHighlights"
              />

            <span>{{ dashboardHighlights ? 'On' : 'Off' }}</span>

          </label>
          <button
            v-if="individualHighlightHidden"
            type="button"
            class="btn btn--secondary btn--sm"
            :disabled="saving === 'highlights'"
            @click="resetHiddenTips"
          >
            Show hidden tips again
          </button>
        </div>
      </div>

      <p class="notification-row__note">
        The guided tour can always be replayed from <strong>Take the tour</strong> in
        the sidebar. Celebration effects are under <strong>Account</strong>.
      </p>

      <p v-if="message" :class="error ? 'error-message' : 'success-message'" role="status">
        {{ message }}
      </p>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import axios from '../api/axios'

const loading = ref(true)
const loadError = ref('')
const saving = ref('')
const message = ref('')
const error = ref(false)
const emailNotifications = ref(false)
const loginNotifications = ref(true)
const emailConsentVersion = ref('')
const emailUpdatedAt = ref('')
const prefs = ref({})
const dashboardHighlights = ref(true)

const individualHighlightHidden = computed(
  () => Boolean(prefs.value.start_here_dismissed_v1 || prefs.value.first_completion_seen_v1)
)

const formatDate = (value) => {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const { data } = await axios.get('/auth/settings')
    emailNotifications.value = data.email_notifications === true
    loginNotifications.value = data.login_notifications !== false
    emailConsentVersion.value = data.email_consent_version || ''
    emailUpdatedAt.value = data.email_consent_updated_at || ''
    prefs.value = { ...(data.notification_prefs || {}) }
    dashboardHighlights.value = prefs.value.dashboard_highlights !== false
  } catch {
    loadError.value = 'Could not load your notification preferences. Try again or refresh the page.'
  } finally {
    loading.value = false
  }
}

onMounted(load)

async function savePrefs(nextPrefs, successMessage) {
  saving.value = 'highlights'
  message.value = ''
  error.value = false
  const previous = { ...prefs.value }
  try {
    await axios.put('/auth/settings', { notification_prefs: nextPrefs })
    prefs.value = nextPrefs
    message.value = successMessage
  } catch {
    prefs.value = previous
    error.value = true
    message.value = 'Could not save your highlight preference. Please try again.'
  } finally {
    saving.value = ''
  }
}

async function saveEmail() {
  saving.value = 'email'
  message.value = ''
  error.value = false
  const next = emailNotifications.value
  try {
    await axios.put('/auth/settings', { email_notifications: next })
    const { data } = await axios.get('/auth/settings')
    emailNotifications.value = data.email_notifications === true
    emailConsentVersion.value = data.email_consent_version || ''
    emailUpdatedAt.value = data.email_consent_updated_at || ''
    message.value = next
      ? 'Email updates are on.'
      : 'Email updates are off. Essential service and security messages may still be sent.'
  } catch {
    emailNotifications.value = !next
    error.value = true
    message.value = 'Could not save your email preference. Please try again.'
  } finally {
    saving.value = ''
  }
}

async function saveLogin() {
  saving.value = 'login'
  message.value = ''
  error.value = false
  const next = loginNotifications.value
  try {
    await axios.put('/auth/settings', { login_notifications: next })
    message.value = next
      ? 'New sign-in alerts are on.'
      : 'New sign-in alerts are off.'
  } catch {
    loginNotifications.value = !next
    error.value = true
    message.value = 'Could not save your sign-in alert preference. Please try again.'
  } finally {
    saving.value = ''
  }
}

async function saveHighlights() {
  const enabled = dashboardHighlights.value
  const next = { ...prefs.value, dashboard_highlights: enabled }
  if (enabled) {
    delete next.start_here_dismissed_v1
    delete next.first_completion_seen_v1
  }
  await savePrefs(
    next,
    enabled
      ? 'Dashboard highlights are on. Hidden cards will appear again on your next dashboard visit.'
      : 'Dashboard highlights are off. You can turn them back on here at any time.'
  )
  dashboardHighlights.value = enabled
}

async function resetHiddenTips() {
  dashboardHighlights.value = true
  const next = {
    ...prefs.value,
    dashboard_highlights: true,
  }
  delete next.start_here_dismissed_v1
  delete next.first_completion_seen_v1
  await savePrefs(next, 'Dashboard highlights are on again.')
}
</script>

<style scoped>
.notification-panel {
  display: grid;
  gap: 0.85rem;
  padding: 1rem 1.15rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.notification-panel__eyebrow {
  margin: 0 0 0.15rem;
  color: var(--accent-text);
  font-size: 0.66rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.notification-panel__lead {
  margin: 0.3rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.notification-panel__state {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.8rem;
}

.notification-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem 1.25rem;
  flex-wrap: wrap;
  padding: 0.75rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
}

.notification-row__copy {
  flex: 1 1 320px;
  min-width: 0;
}

.notification-row__copy h3 {
  margin: 0 0 0.2rem;
  color: var(--text-primary);
  font-size: 0.86rem;
  font-weight: 700;
}

.notification-row__copy p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.78rem;
  line-height: 1.5;
}

.notification-row__meta {
  margin-top: 0.3rem !important;
  color: var(--text-muted) !important;
  font-size: 0.7rem !important;
}

.notification-row__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}

.notification-toggle {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  min-height: 32px;
  padding: 0.15rem 0.35rem;
  color: var(--text-primary);
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}

.notification-toggle input {
  width: 18px;
  height: 18px;
  accent-color: var(--accent);
  cursor: pointer;
}

.notification-toggle:focus-within {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 6px;
}

.notification-row__note {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.72rem;
  line-height: 1.5;
}
</style>
