<template>
      <transition name="fade">
        <div v-if="open" class="modal-overlay" v-modal-dialog="close" @click.self="close">
          <div
            class="modal modal--large user-modal user-modal--edit"
            role="dialog"
            aria-modal="true"
            aria-labelledby="edit-user-title"
          >
            <header class="user-modal__head user-modal__head--compact">
              <div class="user-modal__identity">
                <span class="user-avatar user-avatar--sm" aria-hidden="true" :title="privacyMode ? 'Privacy mode on' : ''">{{ privacyMode ? '•' : userInitials(user) }}</span>
                <div class="user-modal__identity-text">
                  <p class="user-modal__eyebrow">Edit account</p>
                  <!-- The accessible name comes from PrivacyText (a component child the rule cannot see). -->
                  <!-- eslint-disable-next-line vuejs-accessibility/heading-has-content -->
                  <h3 id="edit-user-title" class="user-modal__title"><PrivacyText :value="displayName(user)" /></h3>
                  <p class="user-modal__handle">
                    @<PrivacyText :value="user?.username || ''" fallback="user" />
                    <span v-if="user?.email"> · <PrivacyText :value="user.email" type="email" /></span>
                  </p>
                </div>
              </div>
              <button
                type="button"
                class="user-modal__close"
                aria-label="Close edit user"
                @click="close"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M18 6 6 18M6 6l12 12"/>
                </svg>
              </button>
            </header>

            <form @submit.prevent="saveUserEdits" class="edit-user-form">
              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Identity</h4>
                    <p>How this account appears in courses, reports, and certificates.</p>
                  </div>
                </header>

                <div class="user-form-grid">
                  <div class="form-group">
                    <label for="edit-username">Username</label>
                    <input
                      id="edit-username"
                      v-model="editForm.username"
                      type="text"
                      placeholder="Username"
                      class="form-input"
                      :class="{ 'error': editErrors.username }"
                      autocomplete="username"
                      aria-describedby="edit-username-help"
                    />
                    <p id="edit-username-help" class="user-form-hint">
                      3–50 characters, starting with a letter.
                    </p>
                    <p v-if="editErrors.username" class="error-text">{{ editErrors.username }}</p>
                  </div>

                  <div class="form-group">
                    <label for="edit-email">Email</label>
                    <input
                      id="edit-email"
                      v-model="editForm.email"
                      type="email"
                      placeholder="Email"
                      class="form-input"
                      :class="{ 'error': editErrors.email }"
                      autocomplete="email"
                    />
                    <p v-if="editErrors.email" class="error-text">{{ editErrors.email }}</p>
                  </div>

                  <div class="form-group">
                    <label for="edit-first-name">First name</label>
                    <input
                      id="edit-first-name"
                      v-model="editForm.first_name"
                      type="text"
                      maxlength="80"
                      placeholder="First name"
                      class="form-input"
                      autocomplete="given-name"
                    />
                  </div>

                  <div class="form-group">
                    <label for="edit-last-name">Last name</label>
                    <input
                      id="edit-last-name"
                      v-model="editForm.last_name"
                      type="text"
                      maxlength="80"
                      placeholder="Last name"
                      class="form-input"
                      autocomplete="family-name"
                    />
                  </div>
                </div>
              </section>

              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Access</h4>
                    <p>Role and account state. Changes take effect on the next request.</p>
                  </div>
                </header>

                <div class="user-form-grid user-form-grid--access">
                  <div class="form-group">
                    <label for="edit-role">Role</label>
                    <select id="edit-role" v-model="editForm.role" class="form-select">
                      <option value="student">Student</option>
                      <option value="instructor">Instructor</option>
                      <option value="admin">Admin</option>
                    </select>
                    <p class="user-form-hint">Instructors can author courses and exercises. Admins can manage the platform.</p>
                  </div>
                  <div class="user-form-note">
                    <span class="user-form-note__label">Current state</span>
                    <strong>{{ userAccountStatusLabel(user) }}</strong>
                    <span>Approval and activity changes are audited.</span>
                  </div>
                </div>

                <div class="user-toggle-grid">
                  <label class="user-toggle">
                    <input v-model="editForm.is_approved" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Approved</strong>
                      <small>Can sign in and join courses.</small>
                    </span>
                  </label>
                  <label class="user-toggle">
                    <input v-model="editForm.is_active" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Active</strong>
                      <small>Disabling blocks sign-in without deleting data.</small>
                    </span>
                  </label>
                  <label class="user-toggle">
                    <input v-model="editForm.must_change_password" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Force password change</strong>
                      <small>Require a new password at the next sign-in.</small>
                    </span>
                  </label>
                </div>
              </section>

              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Privacy and age</h4>
                    <p>
                      New accounts start private. Age groups control reporting
                      privacy and public visibility. Under-13 accounts require a
                      parental or guardian consent reference.
                    </p>
                  </div>
                </header>

                <div class="user-form-grid">
                  <div class="form-group">
                    <label for="edit-age-band">Age group</label>
                    <select id="edit-age-band" v-model="editForm.age_band" class="form-select">
                      <option :value="null">Not stated</option>
                      <option value="18_plus">18 or older</option>
                      <option value="16_17">16–17</option>
                      <option value="13_15">13–15</option>
                      <option value="under_13">Under 13 (institution-managed)</option>
                    </select>
                    <p class="user-form-hint">
                      Minors are excluded from reports and public leaderboards, and
                      their public certificate verification is forced off.
                    </p>
                  </div>
                  <div class="form-group">
                    <label for="edit-consent-reference">Parental/guardian consent reference</label>
                    <input
                      id="edit-consent-reference"
                      v-model="editForm.parental_consent_reference"
                      type="text"
                      maxlength="255"
                      class="form-input"
                      :class="{ 'error': editErrors.consent }"
                      placeholder="Reference only, never identity documents"
                    />
                    <p v-if="editErrors.consent" class="error-text">{{ editErrors.consent }}</p>
                    <p v-else class="user-form-hint">
                      Required for under-13 accounts. This is an institution
                      reference, not a scan or identity document.
                    </p>
                  </div>
                </div>
              </section>

              <section class="user-form-section user-form-section--danger">
                <header class="user-form-section__head">
                  <div>
                    <h4>Password reset</h4>
                    <p>Privileged recovery action. This is separate from profile edits.</p>
                  </div>
                  <span class="user-form-section__tag">Audited</span>
                </header>

                <div v-if="editingSelf" class="user-security-note">
                  Use <strong>Profile → Security</strong> to change your own password.
                </div>

                <template v-else>
                  <div class="user-reset-warning" role="note">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                      <path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>
                    </svg>
                    <div>
                      <strong>Resetting this password signs the user out everywhere.</strong>
                      <span>
                        You must re-enter your admin password. The user will be required to choose
                        a new password at the next sign-in.
                      </span>
                    </div>
                  </div>

                  <BaseButton
                    v-if="!showPasswordReset"
                    variant="secondary"
                    size="md"
                    class="user-reset-open"
                    @click="openPasswordReset"
                  >
                    Reset password
                  </BaseButton>

                  <div v-else class="user-reset-panel">
                    <div class="user-form-grid">
                      <div class="form-group">
                        <label for="reset-confirm-username">
                          Type <strong><PrivacyText :value="user?.username || ''" /></strong> to confirm
                        </label>
                        <input
                          id="reset-confirm-username"
                          v-model="passwordResetForm.confirmUsername"
                          type="text"
                          class="form-input"
                          :class="{ 'error': passwordResetErrors.confirmUsername }"
                          autocomplete="off"
                          spellcheck="false"
                        />
                        <p v-if="passwordResetErrors.confirmUsername" class="error-text">
                          {{ passwordResetErrors.confirmUsername }}
                        </p>
                      </div>

                      <div class="form-group">
                        <label for="reset-admin-password">Your admin password</label>
                        <div class="user-password">
                          <input
                            id="reset-admin-password"
                            v-model="passwordResetForm.adminPassword"
                            :type="showAdminPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.adminPassword }"
                            autocomplete="current-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showAdminPassword ? 'Hide admin password' : 'Show admin password'"
                            @click="showAdminPassword = !showAdminPassword"
                          >
                            {{ showAdminPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p class="user-form-hint">Re-authentication is required for this action.</p>
                        <p v-if="passwordResetErrors.adminPassword" class="error-text">
                          {{ passwordResetErrors.adminPassword }}
                        </p>
                      </div>
                    </div>

                    <div class="user-form-grid">
                      <div class="form-group">
                        <label for="reset-new-password">New password</label>
                        <div class="user-password">
                          <input
                            id="reset-new-password"
                            v-model="passwordResetForm.newPassword"
                            :type="showResetPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.newPassword }"
                            autocomplete="new-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showResetPassword ? 'Hide new password' : 'Show new password'"
                            @click="showResetPassword = !showResetPassword"
                          >
                            {{ showResetPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p class="user-form-hint">At least 8 characters with uppercase, lowercase, and a number.</p>
                        <p v-if="passwordResetErrors.newPassword" class="error-text">
                          {{ passwordResetErrors.newPassword }}
                        </p>
                      </div>

                      <div class="form-group">
                        <label for="reset-confirm-password">Confirm new password</label>
                        <div class="user-password">
                          <input
                            id="reset-confirm-password"
                            v-model="passwordResetForm.confirmPassword"
                            :type="showResetConfirmPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.confirmPassword }"
                            autocomplete="new-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showResetConfirmPassword ? 'Hide password confirmation' : 'Show password confirmation'"
                            @click="showResetConfirmPassword = !showResetConfirmPassword"
                          >
                            {{ showResetConfirmPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p v-if="passwordResetErrors.confirmPassword" class="error-text">
                          {{ passwordResetErrors.confirmPassword }}
                        </p>
                      </div>
                    </div>

                    <label class="user-toggle user-toggle--wide">
                      <input
                        v-model="passwordResetForm.mustChangePassword"
                        type="checkbox"
                        class="checkbox-input"
                      />
                      <span>
                        <strong>Require a password change at next sign-in</strong>
                        <small>Recommended. The temporary password is not shown again after this action.</small>
                      </span>
                    </label>

                    <p v-if="passwordResetMessage" class="success-message" role="status">
                      {{ passwordResetMessage }}
                    </p>

                    <div class="user-reset-actions">
                      <BaseButton variant="secondary" size="md" @click="cancelPasswordReset">
                        Cancel
                      </BaseButton>
                      <BaseButton
                        variant="danger"
                        size="md"
                        :disabled="passwordResetLoading"
                        @click="submitPasswordReset"
                      >
                        {{ passwordResetLoading ? 'Resetting...' : 'Reset password' }}
                      </BaseButton>
                    </div>
                  </div>

                  <p v-if="!showPasswordReset && passwordResetMessage" class="success-message" role="status">
                    {{ passwordResetMessage }}
                  </p>
                </template>
              </section>

              <p v-if="editErrorMessage" class="error-message" role="alert">{{ editErrorMessage }}</p>
              <p v-if="editSuccessMessage" class="success-message" role="status">{{ editSuccessMessage }}</p>

              <footer class="user-modal__foot user-modal__foot--sticky">
                <p>Changes are audited. The user is not notified automatically.</p>
                <div class="user-modal__foot-actions">
                  <BaseButton variant="secondary" size="md" @click="close">Cancel</BaseButton>
                  <BaseButton type="submit" variant="primary" size="md" :disabled="editLoading">
                    <span v-if="editLoading">Saving...</span>
                    <span v-else>Save changes</span>
                  </BaseButton>
                </div>
              </footer>
            </form>
          </div>
        </div>
      </transition>
</template>

<script setup>
import { computed, nextTick, reactive, ref, watch } from 'vue'

import axios from '../api/axios'
import PrivacyText from './PrivacyText.vue'
import BaseButton from './ui/BaseButton.vue'
import { usePrivacy } from '../composables/usePrivacy'
import { parseApiError } from '../utils/apiErrors'
import { validatePasswordComplexity } from '../utils/passwordChecks'
import { displayName, userAccountStatusLabel, userInitials } from '../utils/userDisplay'

const props = defineProps({
  open: { type: Boolean, default: false },
  user: { type: Object, default: null },
})

const emit = defineEmits(['close', 'saved', 'notify'])

const { privacyMode } = usePrivacy()

const editForm = reactive({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  is_approved: false,
  role: 'student',
  is_active: true,
  must_change_password: false,
  age_band: null,
  parental_consent_reference: '',
})
const editErrors = reactive({ username: '', email: '', consent: '' })
const editLoading = ref(false)
const editErrorMessage = ref('')
const editSuccessMessage = ref('')

const showPasswordReset = ref(false)
const showAdminPassword = ref(false)
const showResetPassword = ref(false)
const showResetConfirmPassword = ref(false)
const passwordResetLoading = ref(false)
const passwordResetMessage = ref('')
const passwordResetForm = reactive({
  confirmUsername: '',
  adminPassword: '',
  newPassword: '',
  confirmPassword: '',
  mustChangePassword: true,
})
const passwordResetErrors = reactive({
  confirmUsername: '',
  adminPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const editingSelf = computed(() => {
  if (!props.user) return false
  try {
    const me = JSON.parse(localStorage.getItem('user') || '{}')
    return Boolean(me.id) && props.user.id === me.id
  } catch {
    return false
  }
})

function hydrateForm(user) {
  editForm.username = user?.username || ''
  editForm.email = user?.email || ''
  editForm.first_name = user?.first_name || ''
  editForm.last_name = user?.last_name || ''
  editForm.is_approved = user?.is_approved || false
  editForm.role = user?.role || 'student'
  editForm.is_active = user?.is_active !== undefined ? user.is_active : true
  editForm.must_change_password = user?.must_change_password || false
  editForm.age_band = user?.age_band || null
  editForm.parental_consent_reference = user?.parental_consent_reference || ''

  editErrors.username = ''
  editErrors.email = ''
  editErrors.consent = ''
  editErrorMessage.value = ''
  editSuccessMessage.value = ''
  cancelPasswordReset()
}

watch(
  () => [props.open, props.user?.id],
  ([open]) => {
    if (open) hydrateForm(props.user)
  },
  { immediate: true },
)

function close() {
  if (editLoading.value || passwordResetLoading.value) return
  cancelPasswordReset()
  emit('close')
}

function validateEditForm() {
  let isValid = true
  editErrors.username = ''
  editErrors.email = ''
  editErrors.consent = ''

  if (editForm.age_band === 'under_13' && !editForm.parental_consent_reference.trim()) {
    editErrors.consent =
      'An under-13 account requires a parental or guardian consent reference.'
    isValid = false
  }

  if (editForm.username) {
    if (editForm.username.length < 3 || editForm.username.length > 50) {
      editErrors.username = 'Username must be between 3 and 50 characters'
      isValid = false
    } else if (!/^[a-zA-Z][a-zA-Z0-9_-]*$/.test(editForm.username)) {
      editErrors.username = 'Username must start with a letter and contain only letters, numbers, underscores, and hyphens'
      isValid = false
    }
  }

  if (editForm.email) {
    const emailRegex = /^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/
    if (!emailRegex.test(editForm.email)) {
      editErrors.email = 'Invalid email format'
      isValid = false
    }
  }

  return isValid
}

async function saveUserEdits() {
  if (!props.user) return
  editErrorMessage.value = ''
  editSuccessMessage.value = ''

  if (!validateEditForm()) return

  editLoading.value = true

  try {
    // Only send what changed, so an untouched private field is not rewritten.
    const payload = {}
    const user = props.user

    if (editForm.username !== user.username) payload.username = editForm.username
    if (editForm.email !== user.email) payload.email = editForm.email
    if ((editForm.first_name || '') !== (user.first_name || '')) payload.first_name = editForm.first_name.trim()
    if ((editForm.last_name || '') !== (user.last_name || '')) payload.last_name = editForm.last_name.trim()
    if (editForm.is_approved !== user.is_approved) payload.is_approved = editForm.is_approved
    if (editForm.role !== (user.role || 'student')) payload.role = editForm.role
    if (editForm.is_active !== (user.is_active !== undefined ? user.is_active : true)) payload.is_active = editForm.is_active
    if (editForm.must_change_password !== (user.must_change_password || false)) payload.must_change_password = editForm.must_change_password
    if ((editForm.age_band || null) !== (user.age_band || null)) payload.age_band = editForm.age_band || null
    if ((editForm.parental_consent_reference || '') !== (user.parental_consent_reference || '')) {
      payload.parental_consent_reference = editForm.parental_consent_reference.trim() || null
    }

    await axios.put(`/admin/users/${user.id}`, payload)

    editSuccessMessage.value = 'User updated successfully'
    emit('notify', 'User updated successfully')
    emit('saved')

    setTimeout(close, 1000)
  } catch (error) {
    const message = parseApiError(error, 'Failed to update user. Please try again.')
    editErrorMessage.value = message
    emit('notify', message, 'error')
  } finally {
    editLoading.value = false
  }
}

// Password reset is a separate privileged action: it requires re-authentication,
// revokes the target's sessions, and forces a password change.
function openPasswordReset() {
  passwordResetForm.confirmUsername = ''
  passwordResetForm.adminPassword = ''
  passwordResetForm.newPassword = ''
  passwordResetForm.confirmPassword = ''
  passwordResetForm.mustChangePassword = true
  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''
  showAdminPassword.value = false
  showResetPassword.value = false
  showResetConfirmPassword.value = false
  showPasswordReset.value = true
  nextTick(() => document.getElementById('reset-confirm-username')?.focus())
}

function cancelPasswordReset() {
  showPasswordReset.value = false
  passwordResetForm.confirmUsername = ''
  passwordResetForm.adminPassword = ''
  passwordResetForm.newPassword = ''
  passwordResetForm.confirmPassword = ''
  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''
  showAdminPassword.value = false
  showResetPassword.value = false
  showResetConfirmPassword.value = false
}

async function submitPasswordReset() {
  if (!props.user) return

  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''

  let valid = true
  if (passwordResetForm.confirmUsername.trim() !== props.user.username) {
    passwordResetErrors.confirmUsername = `Type ${props.user.username} exactly to confirm`
    valid = false
  }
  if (!passwordResetForm.adminPassword) {
    passwordResetErrors.adminPassword = 'Enter your admin password to re-authenticate'
    valid = false
  }
  const complexityErrors = validatePasswordComplexity(passwordResetForm.newPassword)
  if (complexityErrors.length) {
    passwordResetErrors.newPassword = complexityErrors[0]
    valid = false
  }
  if (passwordResetForm.newPassword !== passwordResetForm.confirmPassword) {
    passwordResetErrors.confirmPassword = 'Passwords do not match'
    valid = false
  }
  if (!valid) return

  passwordResetLoading.value = true
  try {
    const { data } = await axios.post(`/admin/users/${props.user.id}/reset-password`, {
      new_password: passwordResetForm.newPassword,
      admin_password: passwordResetForm.adminPassword,
      must_change_password: passwordResetForm.mustChangePassword,
    })
    const message = data.message || `Password reset for ${props.user.username}`
    passwordResetMessage.value = `${message}. Existing sessions were revoked.`
    emit('notify', passwordResetMessage.value)

    // Never keep the secrets in the component after the request completes.
    passwordResetForm.adminPassword = ''
    passwordResetForm.newPassword = ''
    passwordResetForm.confirmPassword = ''
    passwordResetForm.confirmUsername = ''
    showAdminPassword.value = false
    showResetPassword.value = false
    showResetConfirmPassword.value = false
    showPasswordReset.value = false

    emit('saved')
  } catch (error) {
    const status = error.response?.status
    const detail = error.response?.data?.detail
    if (status === 403) {
      passwordResetErrors.adminPassword = detail || 'Your admin password is incorrect'
    } else if (status === 400) {
      passwordResetErrors.newPassword = detail || 'The password reset was rejected'
    } else {
      passwordResetErrors.newPassword = detail || 'Failed to reset password. Please try again.'
    }
    emit('notify', detail || 'Failed to reset password. Please try again.', 'error')
  } finally {
    passwordResetLoading.value = false
  }
}
</script>

<style scoped>
/* Buttons */
.btn--primary {
  background: var(--accent);
  color: white;
}
.btn--primary:hover {
  background: var(--accent);
}
.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}
.btn--secondary:hover {
  background: var(--nav-label);
}
.btn--danger {
  background: var(--danger);
  color: white;
}
.btn--danger:hover {
  background: var(--danger);
}
.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.form-input {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  padding: 0.625rem 0.875rem;
  color: var(--text-primary);
  font-size: 0.875rem;
}
.form-input:focus {
  border-color: var(--accent);
}
.form-input::placeholder {
  color: var(--text-muted);
}
.form-input::-webkit-calendar-picker-indicator {
  filter: invert(0.85) brightness(1.2);
  cursor: pointer;
}
.form-select {
  padding: 0.5rem 0.75rem;
  background: var(--bg-deeper);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.8125rem;
}
/* Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1.5rem;
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border-color);
}
.modal--large {
  max-width: 900px;
  max-height: 90vh;
  overflow-y: auto;
}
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
/* Edit User Form */
.edit-user-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}
.edit-user-form .form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.edit-user-form .form-group label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-secondary);
}
.edit-user-form .form-input {
  width: 100%;
  padding: 0.75rem;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.9375rem;
}
.edit-user-form .form-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-bg);
}
.edit-user-form .form-input.error {
  border-color: var(--error);
}
.edit-user-form .error-text {
  font-size: 0.8125rem;
  color: var(--error);
  margin-top: 0.25rem;
}
.edit-user-form .error-message {
  font-size: 0.875rem;
  color: var(--error);
  padding: 0.75rem;
  background: rgba(220, 38, 38, 0.1);
  border-radius: 6px;
  border: 1px solid var(--error);
}
.edit-user-form .success-message {
  font-size: 0.875rem;
  color: var(--success);
  padding: 0.75rem;
  background: rgba(34, 197, 94, 0.1);
  border-radius: 6px;
  border: 1px solid var(--success);
}
/* Admin user preview and edit */
.user-modal {
  display: flex;
  flex-direction: column;
  max-width: 1040px;
  max-height: 92vh;
  padding: 0;
  overflow: hidden;
}
.user-modal--edit {
  max-width: 820px;
}
.user-modal__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  background:
    radial-gradient(circle at 0% 0%, color-mix(in srgb, var(--accent) 14%, transparent), transparent 42%),
    var(--bg-secondary);
}
.user-modal__head--compact {
  padding: 1.1rem 1.35rem;
}
.user-modal__identity {
  display: flex;
  align-items: flex-start;
  gap: 0.9rem;
  min-width: 0;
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
.user-avatar--sm {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  font-size: 0.9rem;
}
.user-modal__identity-text {
  min-width: 0;
}
.user-modal__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--accent);
  font-size: 0.64rem;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}
.user-modal__title {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.35rem;
  line-height: 1.2;
  overflow-wrap: anywhere;
}
.user-modal__handle {
  margin: 0.25rem 0 0;
  color: var(--text-muted);
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}
.user-modal__close {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  cursor: pointer;
}
.user-modal__close:hover {
  border-color: var(--accent);
  color: var(--text-primary);
}
.user-modal__close svg {
  width: 16px;
  height: 16px;
}
.user-modal__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.8rem 1.5rem;
  border-top: 1px solid var(--border-color);
  background: var(--bg-secondary);
}
.user-modal__foot p {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.68rem;
}
.user-modal__foot--sticky {
  position: sticky;
  bottom: 0;
  margin: 0 -1.5rem -1.25rem;
}
.user-modal__foot-actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 0.5rem;
}
.edit-user-form {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 1rem;
  min-height: 0;
  padding: 1.25rem 1.5rem;
  overflow-y: auto;
}
.user-form-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.user-form-section__head {
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border-color);
}
.user-form-section__head h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.9rem;
}
.user-form-section__head p {
  margin: 0.2rem 0 0;
  color: var(--text-muted);
  font-size: 0.7rem;
}
.user-form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.85rem 1rem;
}
.user-form-grid--access {
  align-items: start;
}
.user-form-hint {
  margin: 0.3rem 0 0;
  color: var(--text-muted);
  font-size: 0.66rem;
  line-height: 1.4;
}
.user-form-note {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
}
.user-form-note__label {
  color: var(--text-muted);
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.user-form-note strong {
  color: var(--text-primary);
  font-size: 0.8rem;
}
.user-form-note span:last-child {
  color: var(--text-muted);
  font-size: 0.66rem;
}
.user-toggle-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.6rem;
}
.user-toggle {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.65rem 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  cursor: pointer;
}
.user-toggle:has(input:checked) {
  border-color: color-mix(in srgb, var(--accent) 50%, var(--border-color));
  background: color-mix(in srgb, var(--accent) 8%, var(--bg-primary));
}
.user-toggle input {
  flex-shrink: 0;
  margin-top: 0.15rem;
}
.user-toggle span {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}
.user-toggle strong {
  color: var(--text-primary);
  font-size: 0.74rem;
}
.user-toggle small {
  color: var(--text-muted);
  font-size: 0.64rem;
  line-height: 1.35;
}
.user-password {
  position: relative;
  display: flex;
  align-items: center;
}
.user-password .form-input {
  padding-right: 4.2rem;
}
.user-password__toggle {
  position: absolute;
  right: 0.55rem;
  padding: 0.2rem;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: var(--accent);
  font-size: 0.68rem;
  font-weight: 700;
  cursor: pointer;
}
.user-password__toggle:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.user-form-section--danger {
  padding: 0.9rem;
  border: 1px solid color-mix(in srgb, var(--danger) 30%, var(--border-color));
  border-radius: 10px;
  background: color-mix(in srgb, var(--danger) 4%, var(--bg-primary));
}
.user-form-section--danger .user-form-section__head {
  border-bottom-color: color-mix(in srgb, var(--danger) 22%, var(--border-color));
}
.user-form-section__tag {
  flex-shrink: 0;
  padding: 0.18rem 0.45rem;
  border: 1px solid color-mix(in srgb, var(--danger) 35%, var(--border-color));
  border-radius: 999px;
  color: var(--danger);
  font-size: 0.6rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.user-security-note {
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  font-size: 0.76rem;
  line-height: 1.45;
}
.user-security-note strong {
  color: var(--text-primary);
}
.user-reset-warning {
  display: flex;
  align-items: flex-start;
  gap: 0.55rem;
  padding: 0.7rem 0.8rem;
  border: 1px solid color-mix(in srgb, var(--warning) 38%, var(--border-color));
  border-radius: 8px;
  background: color-mix(in srgb, var(--warning) 8%, var(--bg-primary));
}
.user-reset-warning svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
  margin-top: 0.1rem;
  color: var(--warning);
}
.user-reset-warning div {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}
.user-reset-warning strong {
  color: var(--text-primary);
  font-size: 0.76rem;
}
.user-reset-warning span {
  color: var(--text-secondary);
  font-size: 0.7rem;
  line-height: 1.45;
}
.user-reset-open {
  align-self: flex-start;
}
.user-reset-panel {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding-top: 0.25rem;
}
.user-reset-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px solid color-mix(in srgb, var(--danger) 16%, var(--border-color));
}
.user-toggle--wide {
  width: 100%;
}
@media (max-width: 900px) {
  .user-toggle-grid {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 640px) {
  .user-modal {
    max-height: 96vh;
    border-radius: 10px;
  }
  .user-modal__head {
    flex-direction: column;
  }
  .user-modal__foot {
    flex-direction: column;
    align-items: stretch;
    padding: 0.8rem 1rem;
  }
  .user-modal__foot-actions {
    justify-content: flex-end;
  }
  .user-modal__foot--sticky {
    margin: 0 -1rem -1rem;
  }
}
</style>
