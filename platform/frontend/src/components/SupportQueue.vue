<template>
  <section class="support-queue" aria-labelledby="support-queue-title">
    <header class="support-queue__head">
      <div>
        <p class="support-queue__eyebrow">Journey tickets</p>
        <h3 id="support-queue-title">Learner support</h3>
        <p class="support-queue__intro">
          Requests from the <strong>Stuck? Ask for help</strong> control. Claim a
          ticket before working it, and record how it was resolved.
        </p>
      </div>
      <label class="support-queue__filter">
        <span>Status</span>
        <select v-model="status" @change="load">
          <option value="open">Open</option>
          <option value="claimed">Claimed</option>
          <option value="resolved">Resolved</option>
          <option value="">All</option>
        </select>
      </label>
    </header>

    <p v-if="loading" class="support-queue__state">Loading tickets…</p>
    <p v-else-if="error" class="support-queue__state support-queue__state--error" role="alert">
      {{ error }}
    </p>
    <p v-else-if="!tickets.length" class="support-queue__state">
      No tickets in this state.
    </p>

    <ul v-else class="support-queue__list">
      <li v-for="ticket in tickets" :key="ticket.id" class="support-ticket">
        <header class="support-ticket__head">
          <code class="support-ticket__key">{{ ticket.ticket_key }}</code>
          <span class="support-ticket__priority">{{ ticket.priority }}</span>
          <span class="support-ticket__status" :class="`support-ticket__status--${ticket.status}`">
            {{ ticket.status }}
          </span>
          <span class="support-ticket__time">{{ formatDate(ticket.created_at) }}</span>
        </header>
        <p class="support-ticket__meta">
          <strong>{{ ticket.user || 'unknown learner' }}</strong>
          · {{ ticket.lab_name || ticket.lab_slug }}
          · stage {{ ticket.journey_stage || 'unknown' }}
          <span v-if="ticket.assigned_to"> · claimed by {{ ticket.assigned_to }}</span>
        </p>
        <p v-if="ticket.step" class="support-ticket__step">
          <strong>Stuck at:</strong> {{ ticket.step }}
        </p>
        <p class="support-ticket__message">{{ ticket.message }}</p>
        <p class="support-ticket__contact">
          Contact: {{ ticket.contact_email || 'platform account' }}
        </p>
        <p v-if="ticket.resolution_note" class="support-ticket__resolution">
          <strong>Resolution:</strong> {{ ticket.resolution_note }}
        </p>
        <div v-if="ticket.status !== 'resolved'" class="support-ticket__actions">
          <button
            v-if="ticket.status === 'open'"
            type="button"
            class="btn btn--secondary btn--xs"
            :disabled="busyId === ticket.id"
            @click="claim(ticket)"
          >
            Claim
          </button>
          <label class="support-ticket__note">
            <span>Resolution note</span>
            <input
              v-model="notes[ticket.id]"
              type="text"
              maxlength="500"
              placeholder="What fixed it? What did the learner try?"
            />
          </label>
          <button
            type="button"
            class="btn btn--primary btn--xs"
            :disabled="busyId === ticket.id"
            @click="resolve(ticket)"
          >
            Resolve
          </button>
        </div>
      </li>
    </ul>
    <p class="support-queue__message" aria-live="polite">{{ message }}</p>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import axios from '../api/axios'

const status = ref('open')
const tickets = ref([])
const loading = ref(true)
const error = ref('')
const message = ref('')
const busyId = ref(null)
const notes = reactive({})

function formatDate(value) {
  if (!value) return ''
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleString()
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await axios.get('/admin/support/requests', {
      params: { status: status.value },
    })
    tickets.value = data.tickets || []
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not load the support queue.'
  } finally {
    loading.value = false
  }
}

async function claim(ticket) {
  busyId.value = ticket.id
  message.value = ''
  try {
    await axios.post(`/admin/support/requests/${ticket.id}/claim`)
    message.value = `${ticket.ticket_key} claimed.`
    await load()
  } catch (err) {
    message.value = err.response?.data?.detail || 'Could not claim the ticket.'
  } finally {
    busyId.value = null
  }
}

async function resolve(ticket) {
  busyId.value = ticket.id
  message.value = ''
  try {
    await axios.post(`/admin/support/requests/${ticket.id}/resolve`, {
      note: notes[ticket.id] || '',
    })
    message.value = `${ticket.ticket_key} resolved.`
    notes[ticket.id] = ''
    await load()
  } catch (err) {
    message.value = err.response?.data?.detail || 'Could not resolve the ticket.'
  } finally {
    busyId.value = null
  }
}

onMounted(load)
</script>

<style scoped>
.support-queue {
  display: grid;
  gap: 0.6rem;
}

.support-queue__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.75rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.support-queue__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--text-muted);
  font-size: 0.6rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.support-queue__head h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.95rem;
}

.support-queue__intro {
  max-width: 46rem;
  margin: 0.25rem 0 0;
  color: var(--text-secondary);
  font-size: 0.7rem;
  line-height: 1.5;
}

.support-queue__filter {
  display: grid;
  gap: 0.15rem;
  color: var(--text-muted);
  font-size: 0.6rem;
}

.support-queue__filter select {
  padding: 0.35rem 0.45rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font: inherit;
  font-size: 0.72rem;
}

.support-queue__state {
  margin: 0;
  padding: 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.72rem;
}

.support-queue__state--error {
  border-color: var(--danger);
  color: var(--danger);
}

.support-queue__list {
  display: grid;
  gap: 0.55rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.support-ticket {
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.support-ticket__head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.62rem;
}

.support-ticket__key {
  color: var(--accent-text);
  font-family: "JetBrains Mono", ui-monospace, monospace;
}

.support-ticket__priority {
  color: var(--warning-text);
  font-weight: 700;
  text-transform: uppercase;
}

.support-ticket__status {
  padding: 0.05rem 0.35rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  text-transform: uppercase;
  font-weight: 700;
}

.support-ticket__status--open {
  border-color: var(--warning);
  background: var(--warning-bg);
  color: var(--warning-text);
}

.support-ticket__status--claimed {
  border-color: var(--accent);
  background: var(--accent-bg);
  color: var(--accent-text);
}

.support-ticket__status--resolved {
  border-color: var(--success);
  background: var(--success-bg);
  color: var(--success);
}

.support-ticket__time {
  margin-left: auto;
  color: var(--text-muted);
}

.support-ticket__meta,
.support-ticket__step,
.support-ticket__contact,
.support-ticket__resolution {
  margin: 0.35rem 0 0;
  color: var(--text-secondary);
  font-size: 0.68rem;
  line-height: 1.45;
}

.support-ticket__message {
  margin: 0.4rem 0 0;
  padding: 0.45rem 0.55rem;
  border-left: 3px solid var(--warning);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 0.74rem;
  line-height: 1.5;
  white-space: pre-wrap;
}

.support-ticket__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 0.4rem;
  margin-top: 0.55rem;
}

.support-ticket__note {
  display: grid;
  flex: 1 1 18rem;
  gap: 0.15rem;
  color: var(--text-muted);
  font-size: 0.58rem;
}

.support-ticket__note input {
  padding: 0.35rem 0.45rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font: inherit;
  font-size: 0.72rem;
}

.support-queue__message {
  min-height: 1rem;
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.66rem;
}

@media (max-width: 640px) {
  .support-queue__head {
    flex-direction: column;
  }
}
</style>
