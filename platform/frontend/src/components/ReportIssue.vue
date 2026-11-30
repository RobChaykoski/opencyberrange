<template>
  <details class="report-issue">
    <summary class="report-issue__summary">
      <span>Report an issue with this exercise</span>
    </summary>
    <form class="report-issue__form" @submit.prevent="submit">
      <p class="report-issue__note">
        Tell us what happened. This goes to the course team; it does not change
        your result.
      </p>
      <div class="report-issue__quick" role="group" aria-label="Quick problem type">
        <button
          v-for="option in quickOptions"
          :key="option.key"
          type="button"
          class="report-issue__quick-btn"
          :class="{ 'report-issue__quick-btn--active': quick === option.key }"
          @click="chooseQuick(option)"
        >
          {{ option.label }}
        </button>
      </div>
      <label class="report-issue__field">
        <span>What kind of problem is it?</span>
        <select v-model="category">
          <option value="bug">Something is broken</option>
          <option value="confusion">The instructions are unclear</option>
          <option value="content">The content is wrong or out of date</option>
          <option value="other">Something else</option>
        </select>
      </label>
      <label class="report-issue__field">
        <span>What happened?</span>
        <textarea
          v-model.trim="message"
          rows="3"
          maxlength="2000"
          placeholder="What did you do, what did you expect, and what happened instead?"
        />
      </label>
      <label class="report-issue__check">
        <input v-model="anonymous" type="checkbox" />
        <span>Send anonymously</span>
      </label>
      <div class="report-issue__actions">
        <button
          type="submit"
          class="btn btn--secondary btn--sm"
          :disabled="busy || message.length < 10"
        >
          {{ busy ? 'Sending...' : 'Send report' }}
        </button>
        <span v-if="status" class="report-issue__status" role="status">{{ status }}</span>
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
})

const category = ref('bug')
const message = ref('')
const anonymous = ref(false)
const busy = ref(false)
const status = ref('')
const error = ref('')
const quick = ref('')

const quickOptions = [
  {
    key: 'no-flag',
    label: 'No flag found',
    category: 'bug',
    message:
      'I completed the exercise steps but no OCR{...} flag was present in the expected file, output, or service.',
  },
  {
    key: 'flag-rejected',
    label: 'Flag rejected',
    category: 'bug',
    message:
      'I submitted the flag exactly as I found it and the platform rejected it. Please check the stored answer for this lab.',
  },
  {
    key: 'unreachable',
    label: 'Target unreachable',
    category: 'bug',
    message:
      'The lab target did not respond at the address shown in the brief. I confirmed the address and tried again.',
  },
  {
    key: 'workbook',
    label: 'Workbook problem',
    category: 'content',
    message:
      'A workbook step or screenshot does not match what I see in the lab. The step is: ',
  },
]

function chooseQuick(option) {
  quick.value = option.key
  category.value = option.category
  message.value = option.message
}

async function submit() {
  busy.value = true
  status.value = ''
  error.value = ''
  try {
    await axios.post('/issues', {
      lab_slug: props.labSlug,
      step: props.step || undefined,
      category: category.value,
      message: message.value,
      is_anonymous: anonymous.value,
    })
    status.value = 'Report sent. Thank you.'
    message.value = ''
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not send the report.'
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.report-issue {
  margin-top: 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  padding: 0.55rem 0.7rem;
}

.report-issue__summary {
  cursor: pointer;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.report-issue__form {
  display: grid;
  gap: 0.55rem;
  margin-top: 0.55rem;
}

.report-issue__note {
  margin: 0;
  font-size: 0.82rem;
  color: var(--text-muted);
}

.report-issue__quick {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.report-issue__quick-btn {
  padding: 0.25rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  font: inherit;
  font-size: 0.72rem;
  font-weight: 650;
  cursor: pointer;
}

.report-issue__quick-btn:hover {
  border-color: var(--accent);
  color: var(--text-primary);
}

.report-issue__quick-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 1px;
}

.report-issue__quick-btn--active {
  border-color: var(--accent);
  background: var(--accent-bg);
  color: var(--accent-text);
}

.report-issue__field {
  display: grid;
  gap: 0.25rem;
  font-size: 0.84rem;
}

.report-issue__field select,
.report-issue__field textarea {
  padding: 0.45rem 0.55rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font: inherit;
}

.report-issue__check {
  display: flex;
  gap: 0.45rem;
  align-items: center;
  font-size: 0.82rem;
  color: var(--text-secondary);
}

.report-issue__actions {
  display: flex;
  gap: 0.6rem;
  align-items: center;
}

.report-issue__status {
  font-size: 0.82rem;
  color: var(--success);
}
</style>
