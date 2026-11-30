<template>
  <details class="stuck-help">
    <summary class="stuck-help__summary">
      <span class="stuck-help__mark" aria-hidden="true">?</span>
      <span>Stuck? Ask for help</span>
    </summary>
    <form class="stuck-help__form" @submit.prevent="submit">
      <p class="stuck-help__note">
        A person will be notified. Keep working; you do not have to wait.
      </p>
      <label class="stuck-help__field">
        <span>Where are you stuck?</span>
        <input
          v-model.trim="stepValue"
          type="text"
          maxlength="120"
          placeholder="e.g. step 3, copying the flag"
        />
      </label>
      <label class="stuck-help__field">
        <span>What happened?</span>
        <textarea
          v-model.trim="message"
          rows="4"
          maxlength="2000"
          placeholder="What did you try, and what did you see?"
        />
      </label>
      <label class="stuck-help__field">
        <span>Contact email (optional)</span>
        <input
          v-model.trim="contact"
          type="email"
          maxlength="255"
          placeholder="you@example.com"
        />
      </label>
      <p class="stuck-help__hint">
        Do not paste the flag. It is redacted if you do.
      </p>
      <div class="stuck-help__actions">
        <button
          type="submit"
          class="btn btn--primary btn--sm"
          :disabled="busy || message.length < 10"
        >
          {{ busy ? 'Sending…' : 'Send to support' }}
        </button>
        <span v-if="status" class="stuck-help__status" role="status">{{ status }}</span>
      </div>
      <p v-if="error" class="form-error" role="alert">{{ error }}</p>
    </form>
  </details>
</template>

<script setup>
import { ref } from 'vue'

import axios from '../api/axios'

const props = defineProps({
  labSlug: { type: String, required: true },
  step: { type: String, default: '' },
  journeyStage: { type: String, default: 'first-lab' },
})

const stepValue = ref(props.step || '')
const message = ref('')
const contact = ref('')
const busy = ref(false)
const status = ref('')
const error = ref('')

async function submit() {
  busy.value = true
  status.value = ''
  error.value = ''
  try {
    const { data } = await axios.post('/support/requests', {
      lab_slug: props.labSlug,
      step: stepValue.value || undefined,
      message: message.value,
      contact_email: contact.value || undefined,
      journey_stage: props.journeyStage,
    })
    status.value = `Support ticket ${data.ticket_key} created. A person has been notified.`
    message.value = ''
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not send the help request.'
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.stuck-help {
  margin-top: 0.55rem;
  border: 1px solid var(--warning);
  border-radius: 8px;
  background: var(--warning-bg);
  padding: 0.55rem 0.7rem;
}

.stuck-help__summary {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  color: var(--text-primary);
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
}

.stuck-help__mark {
  display: inline-grid;
  place-items: center;
  width: 1.15rem;
  height: 1.15rem;
  border-radius: 999px;
  background: var(--warning);
  color: #1a1a1a;
  font-size: 0.7rem;
  font-weight: 800;
}

.stuck-help__form {
  display: grid;
  gap: 0.5rem;
  margin-top: 0.55rem;
}

.stuck-help__note,
.stuck-help__hint {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.68rem;
  line-height: 1.45;
}

.stuck-help__hint {
  color: var(--text-muted);
}

.stuck-help__field {
  display: grid;
  gap: 0.15rem;
  color: var(--text-secondary);
  font-size: 0.68rem;
}

.stuck-help__field > span {
  font-weight: 650;
}

.stuck-help__field input,
.stuck-help__field textarea {
  padding: 0.4rem 0.5rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font: inherit;
  font-size: 0.75rem;
}

.stuck-help__field input:focus-visible,
.stuck-help__field textarea:focus-visible {
  border-color: var(--accent);
  outline: 2px solid var(--accent);
  outline-offset: 1px;
}

.stuck-help__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.stuck-help__status {
  color: var(--text-secondary);
  font-size: 0.68rem;
}
</style>
