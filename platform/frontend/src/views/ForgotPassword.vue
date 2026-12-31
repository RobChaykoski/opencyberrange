<template>
  <GuestAuthLayout
    brand-subtitle="Account help"
    skip-target="forgot-form"
    hero-label="Password reset steps"
    hero-kicker="Account recovery"
    hero-title="Get back into your labs."
    hero-subtitle="A single-use reset link is the fastest way back to your training. We never send passwords by email."
    hero-note="For your privacy, we show the same confirmation whether or not an email address matches an account."
  >
    <div class="auth-head">
      <h2 class="auth-title">Reset your password</h2>
      <p class="auth-subtitle">
        Enter the email address on your account. If it matches an eligible
        local account, we will send a one-time link that expires in 30 minutes.
      </p>
    </div>

    <div v-if="sent" class="success-message" role="status">
      <p>{{ message }}</p>
      <p class="auth-note">Check your spam folder if it does not arrive within a few minutes.</p>
    </div>

    <form v-else class="auth-form" @submit.prevent="submit" novalidate>
      <div class="form-group">
        <label for="reset-email" class="form-label">Email address</label>
        <input
          id="reset-email"
          v-model="email"
          type="email"
          class="form-input"
          placeholder="you@example.edu"
          autocomplete="email"
          inputmode="email"
          autocapitalize="none"
          autocorrect="off"
          spellcheck="false"
          maxlength="254"
          required
          :disabled="loading"
        />
      </div>

      <p v-if="errorMessage" class="error-message" role="alert">{{ errorMessage }}</p>

      <button type="submit" class="btn btn--primary auth-submit" :disabled="loading || !email.trim()">
        {{ loading ? 'Sending...' : 'Email me a reset link' }}
      </button>
    </form>

    <p class="auth-links">
      <router-link to="/login">Back to sign in</router-link>
      <span v-if="sent" aria-hidden="true">&middot;</span>
      <router-link to="/forgot-password" v-if="sent">Send another link</router-link>
    </p>

    <template #hero>
      <ol class="recovery-steps" aria-label="How password recovery works">
        <li class="recovery-step">
          <span class="recovery-step__num" aria-hidden="true">1</span>
          <span class="recovery-step__body">
            <strong>Request a link</strong>
            <small>Use the email address on your account.</small>
          </span>
        </li>
        <li class="recovery-step">
          <span class="recovery-step__num" aria-hidden="true">2</span>
          <span class="recovery-step__body">
            <strong>Open your email</strong>
            <small>The link works once and expires after 30 minutes.</small>
          </span>
        </li>
        <li class="recovery-step">
          <span class="recovery-step__num" aria-hidden="true">3</span>
          <span class="recovery-step__body">
            <strong>Choose a new password</strong>
            <small>Then sign back in and pick up where you left off.</small>
          </span>
        </li>
      </ol>
    </template>
  </GuestAuthLayout>
</template>

<script setup>
import { ref } from 'vue'
import axios from '../api/axios'
import GuestAuthLayout from '../components/GuestAuthLayout.vue'

const email = ref('')
const loading = ref(false)
const sent = ref(false)
const message = ref('')
const errorMessage = ref('')

async function submit() {
  if (loading.value) return
  errorMessage.value = ''
  loading.value = true
  try {
    const { data } = await axios.post('/auth/forgot-password', {
      email: email.value.trim(),
    })
    message.value = data?.message || 'If that email is registered, we have sent a reset link to it.'
    sent.value = true
  } catch (error) {
    const detail = error.response?.data?.detail
    if (Array.isArray(detail)) {
      errorMessage.value = detail.map((item) => item.msg || JSON.stringify(item)).join('. ')
    } else {
      errorMessage.value = detail || 'Could not send the reset link. Try again in a moment.'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-head {
  margin-bottom: 1.35rem;
}

.auth-title {
  margin: 0 0 0.4rem;
  color: var(--text-primary);
  font-size: 1.35rem;
  line-height: 1.25;
}

.auth-subtitle {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.85rem;
  line-height: 1.5;
}

.auth-form {
  display: grid;
  gap: 1rem;
}

.auth-submit {
  width: 100%;
  justify-content: center;
}

.auth-note {
  margin: 0.6rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
}

.auth-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1.25rem 0 0;
  color: var(--text-muted);
  font-size: 0.82rem;
}

.auth-links a {
  color: var(--accent-text);
  font-weight: 600;
  text-decoration: none;
}

.auth-links a:hover {
  text-decoration: underline;
}

.auth-links a:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
  border-radius: 4px;
}

.recovery-steps {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.recovery-step {
  display: flex;
  align-items: flex-start;
  gap: 0.7rem;
  padding: 0.75rem 0.85rem;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.045);
}

.recovery-step__num {
  display: grid;
  place-items: center;
  flex: 0 0 1.6rem;
  width: 1.6rem;
  height: 1.6rem;
  border: 1px solid rgba(147, 197, 253, 0.45);
  border-radius: 50%;
  background: rgba(59, 130, 246, 0.18);
  color: #dbeafe;
  font-size: 0.72rem;
  font-weight: 800;
}

.recovery-step__body {
  min-width: 0;
}

.recovery-step__body strong {
  display: block;
  color: #f1f5f9;
  font-size: 0.82rem;
  font-weight: 600;
}

.recovery-step__body small {
  display: block;
  margin-top: 0.1rem;
  color: #94a3b8;
  font-size: 0.72rem;
  line-height: 1.45;
}
</style>
