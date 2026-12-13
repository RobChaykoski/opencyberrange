<template>
      <transition name="fade">
        <div v-if="open" class="modal-overlay" v-modal-dialog="requestClose()" @click.self="requestClose()">
          <div
            class="modal modal--xlarge user-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="user-details-title"
          >
            <header class="user-modal__head">
              <div class="user-modal__identity">
                <span class="user-avatar" aria-hidden="true" :title="privacyMode ? 'Privacy mode on' : ''">{{ privacyMode ? '•' : userInitials(userDetails) }}</span>
                <div class="user-modal__identity-text">
                  <p class="user-modal__eyebrow">Account record</p>
                  <h3 id="user-details-title" class="user-modal__title"><PrivacyText :value="displayName(userDetails)" /></h3>
                  <p class="user-modal__handle">
                    @<PrivacyText :value="userDetails?.username || ''" fallback="loading" />
                    <span v-if="userDetails?.email"> · <PrivacyText :value="userDetails.email" type="email" /></span>
                  </p>
                  <div v-if="userDetails" class="user-modal__badges">
                    <span class="status-badge" :class="userRoleBadgeClass(userDetails)">
                      {{ userRoleLabel(userDetails) }}
                    </span>
                    <span class="status-badge" :class="userAccountBadgeClass(userDetails)">
                      {{ userAccountStatusLabel(userDetails) }}
                    </span>
                    <span
                      class="status-badge"
                      :class="userDetails.vpn_registered ? 'status-badge--approved' : 'status-badge--pending'"
                    >
                      {{ userDetails.vpn_registered ? 'VPN ready' : 'VPN not set up' }}
                    </span>
                    <span v-if="userDetails.must_change_password" class="status-badge status-badge--pending">
                      Password change required
                    </span>
                  </div>
                </div>
              </div>
              <div class="user-modal__head-actions">
                <button
                  v-if="userDetails"
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="openEdit"
                >
                  Edit user
                </button>
                <button
                  type="button"
                  class="user-modal__close"
                  aria-label="Close user details"
                  @click="requestClose()"
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                    <path d="M18 6 6 18M6 6l12 12"/>
                  </svg>
                </button>
              </div>
            </header>

            <div v-if="loadingUserDetails" class="user-modal__loading" aria-live="polite">
              <div class="user-skeleton user-skeleton--hero"></div>
              <div class="user-skeleton-row">
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
              </div>
              <div class="user-skeleton user-skeleton--table"></div>
            </div>

            <div v-else-if="!userDetails" class="user-empty">
              <p>Could not load this account record.</p>
              <button type="button" class="btn btn--secondary btn--sm" @click="retryLoad()">
                Try again
              </button>
            </div>

            <div v-else class="user-details-content">
              <section class="user-stat-row" aria-label="Learning summary">
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--accent" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Exercises completed</span>
                    <strong class="user-stat__value">{{ userDetails.total_labs_completed }}</strong>
                    <span class="user-stat__hint">{{ userTrackCount }} track{{ userTrackCount === 1 ? '' : 's' }} covered</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--warning" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><circle cx="12" cy="12" r="4"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Flag attempts</span>
                    <strong class="user-stat__value">{{ userDetails.total_flag_attempts }}</strong>
                    <span class="user-stat__hint">Across this account</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--success" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12c.5.5 1 1.2 1 2h6c0-.8.5-1.5 1-2A7 7 0 0 0 12 2Z"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Hints used</span>
                    <strong class="user-stat__value">{{ userDetails.total_hints_used }}</strong>
                    <span class="user-stat__hint">{{ userHintsPerCompletion }} per completion</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--purple" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Avg. time</span>
                    <strong class="user-stat__value">
                      {{ userDetails.average_time_per_lab ? `${userDetails.average_time_per_lab} min` : '—' }}
                    </strong>
                    <span class="user-stat__hint">Per completed exercise</span>
                  </div>
                </article>
              </section>

              <div class="user-details-grid">
                <section class="user-panel">
                  <header class="user-panel__head">
                    <div>
                      <h4>Account</h4>
                      <p>Identity, access, and sign-in state.</p>
                    </div>
                  </header>
                  <dl class="user-facts">
                    <div class="user-fact">
                      <dt>Username</dt>
                      <dd><PrivacyText :value="userDetails.username" /></dd>
                    </div>
                    <div v-if="userDetails.first_name || userDetails.last_name" class="user-fact">
                      <dt>Name</dt>
                      <dd><PrivacyText :value="[userDetails.first_name, userDetails.last_name].filter(Boolean).join(' ')" /></dd>
                    </div>
                    <div class="user-fact">
                      <dt>Email</dt>
                      <dd class="user-fact__wrap"><PrivacyText :value="userDetails.email" type="email" /></dd>
                    </div>
                    <div v-if="userDetails.student_id" class="user-fact">
                      <dt>Student ID</dt>
                      <dd><PrivacyText :value="userDetails.student_id" /></dd>
                    </div>
                    <div class="user-fact">
                      <dt>Role</dt>
                      <dd>
                        <span class="status-badge" :class="userRoleBadgeClass(userDetails)">
                          {{ userRoleLabel(userDetails) }}
                        </span>
                      </dd>
                    </div>
                    <div class="user-fact">
                      <dt>Account created</dt>
                      <dd>{{ formatDate(userDetails.created_at) }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>Last sign-in</dt>
                      <dd>{{ userDetails.last_login_at ? formatDate(userDetails.last_login_at) : 'No sign-in recorded' }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>Password</dt>
                      <dd>{{ userDetails.must_change_password ? 'Change required at next sign-in' : 'Set by the user' }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>VPN</dt>
                      <dd>{{ userDetails.vpn_registered ? 'Registered' : 'Not registered' }}</dd>
                    </div>
                  </dl>
                </section>

                <section class="user-panel">
                  <header class="user-panel__head">
                    <div>
                      <h4>Active sessions</h4>
                      <p>Running lab environments for this account.</p>
                    </div>
                    <span class="user-panel__count">{{ userDetails.active_sessions?.length || 0 }}</span>
                  </header>
                  <div v-if="userDetails.active_sessions && userDetails.active_sessions.length" class="user-session-list">
                    <article v-for="session in userDetails.active_sessions" :key="session.id" class="user-session">
                      <div class="user-session__top">
                        <strong>{{ session.lab_name }}</strong>
                        <span class="session-status session-status--running">{{ session.status }}</span>
                      </div>
                      <div class="user-session__meta">
                        <span>Started {{ formatDate(session.started_at) }}</span>
                        <span v-if="session.expires_at">Expires {{ formatDate(session.expires_at) }}</span>
                        <span v-if="session.targets?.length">{{ session.targets.length }} target{{ session.targets.length === 1 ? '' : 's' }}</span>
                      </div>
                    </article>
                  </div>
                  <div v-else class="user-panel__empty">
                    <p>No active lab sessions.</p>
                    <span>The account is not consuming a lab slot right now.</span>
                  </div>
                </section>
              </div>

              <section class="user-panel">
                <header class="user-panel__head user-panel__head--stack">
                  <div>
                    <h4>Completed exercises</h4>
                    <p>
                      {{ filteredUserCompletions.length }} of {{ userDetails.completions?.length || 0 }} shown
                    </p>
                  </div>
                  <label class="user-search">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                      <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
                    </svg>
                    <input
                      v-model="userCompletionFilter"
                      type="search"
                      placeholder="Filter by exercise or track"
                      aria-label="Filter completed exercises"
                    />
                  </label>
                </header>

                <div v-if="!userDetails.completions || userDetails.completions.length === 0" class="user-empty user-empty--inline">
                  <p>No exercises completed yet.</p>
                  <span>Completion evidence appears here after the first successful flag.</span>
                </div>
                <div v-else-if="filteredUserCompletions.length === 0" class="user-empty user-empty--inline">
                  <p>No exercises match “{{ userCompletionFilter }}”.</p>
                  <button type="button" class="user-link-btn" @click="userCompletionFilter = ''">Clear filter</button>
                </div>
                <div v-else class="table-container">
                  <table class="data-table user-completions-table">
                    <thead>
                      <tr>
                        <th scope="col">Exercise</th>
                        <th scope="col">Track / level</th>
                        <th scope="col">Completed</th>
                        <th scope="col">Attempts</th>
                        <th scope="col">Hints</th>
                        <th scope="col">Time</th>
                        <th class="cell-actions">Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="completion in filteredUserCompletions" :key="completion.lab_id">
                        <td class="cell-primary">{{ completion.lab_name }}</td>
                        <td>
                          <span class="user-track">{{ completion.track_name || 'Uncategorised' }}</span>
                          <small v-if="completion.level_number" class="user-level">Level {{ completion.level_number }}</small>
                        </td>
                        <td>{{ formatDate(completion.completed_at) }}</td>
                        <td>{{ completion.attempts }}</td>
                        <td>{{ completion.hints_used }}</td>
                        <td>{{ completion.time_spent_minutes ? `${completion.time_spent_minutes} min` : '—' }}</td>
                        <td class="cell-actions">
                          <button
                            type="button"
                            @click="resetLabForUser(userDetails.id, completion.lab_id, completion.lab_name)"
                            class="btn btn--secondary btn--sm"
                            :disabled="resettingLab"
                            title="Reset this exercise for the user"
                          >
                            Reset
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </section>
            </div>

            <footer class="user-modal__foot">
              <p>Read-only account preview. Resetting an exercise requires confirmation.</p>
              <button type="button" @click="requestClose()" class="btn btn--secondary">Close</button>
            </footer>
          </div>
        </div>
      </transition>
</template>

<script setup>
// User details modal. Reads one account record and shows the learning summary,
// sessions, and completions, with a per-exercise reset. It owns the fetch, the
// completion filter, and the reset; the page owns only whether the modal is open
// and which account it is for, so the table's row action stays a one-line emit.
import { computed, ref, watch } from 'vue'

import axios from '../api/axios'
import { usePrivacy } from '../composables/usePrivacy'
import { parseApiError } from '../utils/apiErrors'
import { displayName, userAccountStatusLabel, userInitials } from '../utils/userDisplay'
import { formatDate } from '../utils/timezone'

import PrivacyText from './PrivacyText.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  userId: { type: [Number, String], default: null },
})

const emit = defineEmits(['close', 'edit', 'notify', 'refreshed'])

const { privacyMode } = usePrivacy()

const userDetails = ref(null)
const loadingUserDetails = ref(false)
const userCompletionFilter = ref('')
const resettingLab = ref(false)

const filteredUserCompletions = computed(() => {
  const rows = userDetails.value?.completions || []
  const query = userCompletionFilter.value.trim().toLowerCase()
  if (!query) return rows
  return rows.filter((row) =>
    [row.lab_name, row.track_name]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(query))
  )
})

const userTrackCount = computed(() => {
  const tracks = (userDetails.value?.completions || [])
    .map((row) => row.track_name)
    .filter(Boolean)
  return new Set(tracks).size
})

const userHintsPerCompletion = computed(() => {
  const total = userDetails.value?.total_labs_completed || 0
  if (!total) return '—'
  return ((userDetails.value?.total_hints_used || 0) / total).toFixed(1)
})

const userRole = (user) => user?.role || (user?.is_admin ? 'admin' : 'student')

const userRoleLabel = (user) => {
  const role = userRole(user)
  return role === 'admin' ? 'Admin' : role === 'instructor' ? 'Instructor' : 'Student'
}

const userRoleBadgeClass = (user) => {
  const role = userRole(user)
  if (role === 'admin') return 'status-badge--admin'
  if (role === 'instructor') return 'status-badge--instructor'
  return 'status-badge--approved'
}

const userAccountBadgeClass = (user) => {
  if (!user) return 'status-badge--pending'
  if (user.is_locked) return 'status-badge--locked'
  if (!user.is_approved) return 'status-badge--pending'
  if (user.is_active === false) return 'status-badge--locked'
  return 'status-badge--approved'
}

const requestClose = () => emit('close')

const openEdit = () => {
  if (userDetails.value) emit('edit', userDetails.value)
}

async function load() {
  if (!props.userId) return
  userCompletionFilter.value = ''
  userDetails.value = null
  loadingUserDetails.value = true
  try {
    const { data } = await axios.get(`/admin/users/${props.userId}/details`)
    userDetails.value = data
  } catch (e) {
    emit('notify', parseApiError(e, 'Failed to load user details'), 'error')
    userDetails.value = null
  } finally {
    loadingUserDetails.value = false
  }
}

const retryLoad = () => load()

const resetLabForUser = async (userId, labId, labName) => {
  if (!confirm(`Are you sure you want to reset "${labName}" for this user? This will:\n\n- Delete the completion record\n- Clear all flag attempts and hint requests\n- Stop any active session for this exercise\n\nThe user will be able to replay this exercise from the beginning.`)) {
    return
  }

  resettingLab.value = true
  try {
    const { data } = await axios.post(`/admin/users/${userId}/labs/${labId}/reset`)
    emit('notify', data.message || 'Exercise reset successfully', 'success')
    await load()
    emit('refreshed')
  } catch (e) {
    emit('notify', parseApiError(e, 'Failed to reset exercise'), 'error')
  } finally {
    resettingLab.value = false
  }
}

watch(
  () => [props.open, props.userId],
  ([open]) => {
    if (open) load()
  },
  { immediate: true }
)
</script>

<style scoped>
.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 0.5rem 0.75rem;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.data-table th {
  font-size: 0.6875rem;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.data-table td {
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.cell-primary {
  color: var(--text-primary);
  font-weight: 500;
}

.cell-actions {
  display: flex;
  gap: 0.5rem;
}

.port-test-result .status-badge {
  font-size: 0.6875rem;
  padding: 0.1rem 0.35rem;
  font-family: 'JetBrains Mono', monospace;
}

.modal--xlarge {
  max-width: 1100px;
  max-height: 90vh;
  overflow-y: auto;
}

.user-table .cell-actions {
  flex-wrap: nowrap;
}

.user-avatar {
  display: grid;
  place-items: center;
  width: 54px;
  height: 54px;
  flex-shrink: 0;
  border-radius: 14px;
  border: 1px solid color-mix(in srgb, var(--accent) 34%, var(--border-color));
  background: color-mix(in srgb, var(--accent) 16%, var(--bg-tertiary));
  color: var(--accent);
  font-size: 1.1rem;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.user-modal__close:focus-visible,
.user-link-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.user-details-content {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 1rem;
  min-height: 0;
  padding: 1.25rem 1.5rem;
  overflow-y: auto;
}

.user-stat {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  min-width: 0;
  padding: 0.8rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}

.user-panel {
  overflow: hidden;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}

.user-fact {
  min-width: 0;
  padding: 0.45rem 0;
  border-bottom: 1px solid color-mix(in srgb, var(--border-color) 70%, transparent);
}

.user-fact dt {
  color: var(--text-muted);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.user-fact dd {
  margin: 0.12rem 0 0;
  color: var(--text-primary);
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}

.user-session {
  padding: 0.6rem 0.65rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
}

.user-search {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  min-width: 210px;
  padding: 0.3rem 0.5rem;
  border: 1px solid var(--border-color);
  border-radius: 7px;
  background: var(--bg-primary);
}

.user-search svg {
  width: 13px;
  height: 13px;
  flex-shrink: 0;
  color: var(--text-muted);
}

.user-search input {
  width: 100%;
  border: 0;
  background: transparent;
  color: var(--text-primary);
  font-size: 0.72rem;
}

.user-search input::placeholder {
  color: var(--text-muted);
}

.user-completions-table {
  width: 100%;
}

.user-track {
  display: block;
  color: var(--text-primary);
  font-size: 0.74rem;
}

.user-level {
  display: block;
  margin-top: 0.1rem;
  color: var(--text-muted);
  font-size: 0.62rem;
}

.user-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.35rem;
  padding: 1.4rem;
  text-align: center;
}

.user-empty p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.82rem;
}

.user-empty span {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.user-link-btn {
  padding: 0;
  border: 0;
  background: none;
  color: var(--accent);
  font-size: 0.72rem;
  text-decoration: underline;
  cursor: pointer;
}

.user-skeleton {
  height: 54px;
  border-radius: 8px;
  background: linear-gradient(
    90deg,
    var(--bg-tertiary) 25%,
    color-mix(in srgb, var(--bg-tertiary) 55%, var(--bg-secondary)) 37%,
    var(--bg-tertiary) 63%
  );
  background-size: 400% 100%;
  animation: user-shimmer 1.4s ease infinite;
}

.user-skeleton-row .user-skeleton {
  height: 72px;
}
.modal--large {
  max-width: 900px;
  max-height: 90vh;
  overflow-y: auto;
}
.modal-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--hover-text) !important;
  margin: 0 0 0.25rem 0;
}
.modal-subtitle {
  font-size: 0.875rem;
  color: var(--text-muted) !important;
  margin: 0 0 1rem 0;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}
/* Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
.modal .form-input {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--nav-label) !important;
  border-radius: 6px;
  padding: 0.75rem 1rem;
  color: var(--hover-text) !important;
  font-size: 1rem;
  width: 100%;
}
.modal .form-input:focus {
  border-color: var(--accent) !important;
}
.modal-actions .btn {
  padding: 0.625rem 1.25rem;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  border: none;
}
.modal-actions .btn--secondary {
  background: var(--bg-tertiary) !important;
  color: var(--hover-text) !important;
}
.modal-actions .btn--secondary:hover {
  background: var(--nav-label) !important;
}
.modal-actions .btn--primary {
  background: var(--accent) !important;
  color: white !important;
}
.modal-actions .btn--primary:hover {
  background: var(--accent) !important;
}
/* Modal */
/* Global modal styles (not scoped to work with CSS variables) */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8) !important;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modal {
  background: var(--bg-secondary) !important;
  border-radius: 12px;
  padding: 1.5rem;
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}
</style>
