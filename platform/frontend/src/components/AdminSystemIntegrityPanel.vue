<template>
<div class="panel-header">
  <h3 class="section-title">Data integrity</h3>
  <BaseButton variant="secondary" size="md" :disabled="dataIntegrityLoading" @click="fetchDataIntegrity">
    {{ dataIntegrityLoading ? 'Checking...' : 'Refresh' }}
  </BaseButton>
</div>
<p class="section-desc">
  The append-only ledger records application writes to
  {{ dataIntegrity?.coverage_tables || 16 }} critical tables. Daily
  quality and chain checks run from the host schedule; weekly
  signed checksum manifests are kept outside the database.
</p>
<p class="section-desc">
  An <strong>unattributed</strong> write means the database recorded
  a change without an authenticated application actor. It can come
  from a manual <code>psql</code> session, a maintenance or migration
  script, a backup restore, or a host-side tool. It is not
  automatically a security incident, but it should be traced before
  it is accepted.
</p>
<div class="integrity-authority">
  <strong>Review authority</strong>
  <p>
    Only administrators can record a review. The review stores the
    reviewer, decision, and note in the admin audit log and the
    append-only ledger. It never edits or deletes the original
    evidence; the write stays visible until it ages out of the
    seven-day window.
  </p>
</div>

<EmptyState v-if="dataIntegrityLoading && !dataIntegrity">
  Checking the integrity ledger...
</EmptyState>
<EmptyState v-else-if="dataIntegrityError" variant="error" role="alert">
  {{ dataIntegrityError }}
</EmptyState>
<template v-else-if="dataIntegrity">
  <div
    class="integrity-summary"
    :class="`integrity-summary--${dataIntegrity.status}`"
    role="status"
    aria-live="polite"
  >
    <span class="integrity-summary__icon" aria-hidden="true">
      <template v-if="dataIntegrity.status === 'ok'">&#10003;</template>
      <template v-else-if="dataIntegrity.status === 'warning'">&#9888;</template>
      <template v-else>&#10007;</template>
    </span>
    <div>
      <strong class="integrity-summary__title">{{ dataIntegrity.label }}</strong>
      <p class="integrity-summary__text">{{ dataIntegrity.message }}</p>
    </div>
  </div>

  <div class="integrity-metrics">
    <div class="integrity-metric">
      <span class="integrity-metric__label">Ledger entries</span>
      <span class="integrity-metric__value">{{ Number(dataIntegrity.entries || 0).toLocaleString() }}</span>
      <span class="integrity-metric__hint">Append-only change records</span>
    </div>
    <div class="integrity-metric">
      <span class="integrity-metric__label">Last recorded write</span>
      <span class="integrity-metric__value">
        {{ dataIntegrity.last_entry_at ? formatDate(dataIntegrity.last_entry_at) : 'No writes yet' }}
      </span>
      <span class="integrity-metric__hint">Most recent ledger entry</span>
    </div>
    <div class="integrity-metric">
      <span class="integrity-metric__label">Unattributed writes</span>
      <span class="integrity-metric__value">{{ Number(dataIntegrity.unattributed_7d || 0).toLocaleString() }}</span>
      <span class="integrity-metric__hint">Last 7 days</span>
    </div>
    <div class="integrity-metric">
      <span class="integrity-metric__label">Open reviews</span>
      <span class="integrity-metric__value">{{ Number(dataIntegrity.unreviewed_7d || 0).toLocaleString() }}</span>
      <span class="integrity-metric__hint">No administrator review recorded</span>
    </div>
    <div class="integrity-metric">
      <span class="integrity-metric__label">Covered tables</span>
      <span class="integrity-metric__value">{{ dataIntegrity.coverage_tables }}</span>
      <span class="integrity-metric__hint">Critical data tables</span>
    </div>
  </div>

  <div v-if="dataIntegrity.unattributed?.length" class="integrity-unattributed">
    <h4 class="integrity-subtitle">Unattributed writes in the last 7 days</h4>
    <p class="section-desc">
      Trace the write before recording a decision. Match its time to
      a deployment, migration, restore, or maintenance window; check
      database access and host logs; and confirm the table and
      operation are expected. If they are not, choose
      <strong>Escalated</strong> and follow your security incident
      process.
    </p>
    <div class="integrity-table-wrap">
      <table class="integrity-table">
        <thead>
          <tr>
            <th scope="col">Table</th>
            <th scope="col">Operation</th>
            <th scope="col">Count</th>
            <th scope="col">Review</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in dataIntegrity.unattributed" :key="`${row.table}-${row.operation}`">
            <td class="integrity-table__mono">{{ row.table }}</td>
            <td>{{ row.operation }}</td>
            <td>
              {{ row.count }}
              <span v-if="row.review && row.unreviewed_count > 0" class="integrity-new-count">
                ({{ row.unreviewed_count }} new)
              </span>
            </td>
            <td class="integrity-review-cell">
              <template v-if="row.review">
                <span
                  class="integrity-badge"
                  :class="`integrity-badge--${row.review.decision}`"
                >
                  {{ integrityDecisionLabel(row.review.decision) }}
                </span>
                <div class="integrity-review-meta">
                  Reviewed by <strong>{{ row.review.reviewed_by }}</strong>
                  on {{ formatDate(row.review.reviewed_at) }}
                </div>
                <p class="integrity-review-note">{{ row.review.note }}</p>
                <p v-if="row.unreviewed_count > 0" class="integrity-new-note">
                  {{ row.unreviewed_count }} unattributed write{{ row.unreviewed_count === 1 ? '' : 's' }}
                  after this review need{{ row.unreviewed_count === 1 ? 's' : '' }} a fresh review.
                </p>
              </template>
              <form v-if="(!row.review || row.unreviewed_count > 0) && reviewForm(row)" class="integrity-review-form" @submit.prevent="submitIntegrityReview(row)">
                <label :for="`integrity-decision-${row.table}-${row.operation}`">
                  Decision
                </label>
                <select
                  :id="`integrity-decision-${row.table}-${row.operation}`"
                  v-model="reviewForm(row).decision"
                  class="form-input form-input--sm"
                >
                  <option
                    v-for="option in integrityDecisions"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select>
                <label :for="`integrity-note-${row.table}-${row.operation}`">
                  Review note
                </label>
                <textarea
                  :id="`integrity-note-${row.table}-${row.operation}`"
                  v-model="reviewForm(row).note"
                  class="form-input form-input--sm"
                  rows="2"
                  maxlength="2000"
                  placeholder="What did you check, and why is this expected or escalated?"
                ></textarea>
                <label class="integrity-confirm">
                  <input
                    v-model="reviewForm(row).confirmed"
                    type="checkbox"
                  />
                  <span>I confirm this review is accurate and within my authority.</span>
                </label>
                <BaseButton
                  type="submit"
                  variant="secondary"
                  size="md"
                  :disabled="reviewSaving === reviewKey(row)"
                >
                  {{ reviewSaving === reviewKey(row) ? 'Recording...' : 'Record review' }}
                </BaseButton>
              </form>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="reviewMessage" class="success-message" role="status">{{ reviewMessage }}</p>
    <Alert v-if="reviewError">{{ reviewError }}</Alert>
  </div>

  <div class="integrity-schedule">
    <h4 class="integrity-subtitle">How this is verified</h4>
    <ul class="integrity-schedule__list">
      <li><strong>Daily:</strong> data-quality and ledger-chain checks.</li>
      <li><strong>Weekly:</strong> a signed SHA-256 checksum manifest.</li>
      <li><strong>Quarterly:</strong> a restore drill against the latest backup.</li>
    </ul>
    <p class="integrity-note">
      This view reports live ledger activity. Full chain, checksum,
      and quality verification runs on the host schedule, not in
      this request. Keep the signed manifests and check output on a
      separate host or backup target.
    </p>
  </div>

  <p class="integrity-note">
    Status checked {{ formatDate(dataIntegrity.checked_at) }}.
  </p>
</template>
</template>

<script setup>
// Data integrity: the append-only ledger view. Self-contained — it fetches when
// the sub-tab mounts and owns the review forms, so the parent only decides when
// to show it.
import { onMounted, reactive, ref } from 'vue'

import axios from '../api/axios'
import { formatDate } from '../utils/timezone'

import Alert from './ui/Alert.vue'
import BaseButton from './ui/BaseButton.vue'
import EmptyState from './ui/EmptyState.vue'

const dataIntegrity = ref(null)
const dataIntegrityLoading = ref(false)
const dataIntegrityError = ref('')
const reviewForms = reactive({})
const reviewSaving = ref('')
const reviewMessage = ref('')
const reviewError = ref('')


const integrityDecisions = [
  { value: 'expected', label: 'Expected — traced to an approved change', short: 'Expected' },
  { value: 'investigated', label: 'Investigated — no further action', short: 'Investigated' },
  { value: 'escalated', label: 'Escalated — security review requested', short: 'Escalated' },
]

const reviewKey = (row) => `${row.table}-${row.operation}`

const reviewForm = (row) => reviewForms[reviewKey(row)]

const syncReviewForms = () => {
  const next = {}
  for (const row of dataIntegrity.value?.unattributed || []) {
    if (row.review && !(row.unreviewed_count > 0)) continue
    const key = reviewKey(row)
    next[key] = reviewForms[key] || {
      decision: 'expected',
      note: '',
      confirmed: false,
    }
  }
  for (const key of Object.keys(reviewForms)) {
    if (!next[key]) delete reviewForms[key]
  }
  Object.assign(reviewForms, next)
}

const integrityDecisionLabel = (value) =>
  integrityDecisions.find((item) => item.value === value)?.short || value

async function submitIntegrityReview(row) {
  const form = reviewForm(row)
  const key = reviewKey(row)
  reviewMessage.value = ''
  reviewError.value = ''
  if (!form) return
  if (!form.confirmed) {
    reviewError.value = 'Confirm that you are authorized to record this review.'
    return
  }
  if (form.note.trim().length < 10) {
    reviewError.value = 'Add a review note of at least 10 characters.'
    return
  }
  reviewSaving.value = key
  try {
    const { data } = await axios.post('/admin/system/data-integrity/review', {
      table: row.table,
      operation: row.operation,
      decision: form.decision,
      note: form.note.trim(),
    })
    reviewMessage.value = data?.message || 'Review recorded.'
    delete reviewForms[key]
    await fetchDataIntegrity()
  } catch (e) {
    reviewError.value =
      e.response?.data?.detail || 'Could not record the review. Refresh and try again.'
  } finally {
    reviewSaving.value = ''
  }
}

const fetchDataIntegrity = async () => {
  dataIntegrityLoading.value = true
  dataIntegrityError.value = ''
  try {
    const { data } = await axios.get('/admin/system/data-integrity')
    dataIntegrity.value = data
    syncReviewForms()
  } catch (e) {
    dataIntegrityError.value =
      e.response?.data?.detail || 'Could not load the data-integrity status.'
  } finally {
    dataIntegrityLoading.value = false
  }
}

onMounted(fetchDataIntegrity)
</script>

<style scoped>
.integrity-summary {
  display: flex;
  gap: 0.75rem;
  align-items: flex-start;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 0.5rem;
  padding: 1rem;
  margin-bottom: 1rem;
}

.integrity-summary--ok {
  border-left-color: var(--success);
  background: var(--success-bg);
}

.integrity-summary--warning {
  border-left-color: var(--warning);
  background: var(--warning-bg);
}

.integrity-summary--error {
  border-left-color: var(--danger);
  background: var(--danger-bg);
}

.integrity-summary__icon {
  font-size: 1rem;
  line-height: 1.4;
  width: 1.25rem;
  text-align: center;
  flex-shrink: 0;
}

.integrity-summary--ok .integrity-summary__icon { color: var(--success); }
.integrity-summary--warning .integrity-summary__icon { color: var(--warning); }
.integrity-summary--error .integrity-summary__icon { color: var(--danger); }

.integrity-summary__title {
  display: block;
  font-size: 0.9rem;
  color: var(--text-primary);
  margin-bottom: 0.2rem;
}

.integrity-summary__text {
  margin: 0;
  font-size: 0.8125rem;
  line-height: 1.5;
  color: var(--text-secondary);
}

.integrity-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}

.integrity-metric {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  padding: 0.9rem 1rem;
  min-width: 0;
}

.integrity-metric__label {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.integrity-metric__value {
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.integrity-metric__hint {
  font-size: 0.72rem;
  color: var(--text-muted);
}

.integrity-subtitle {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.35rem;
}

.integrity-unattributed {
  margin-bottom: 1.25rem;
}

.integrity-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
}

.integrity-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8125rem;
}

.integrity-table th,
.integrity-table td {
  text-align: left;
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--border-color);
  color: var(--text-secondary);
}

.integrity-table th {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-muted);
  background: var(--bg-primary);
}

.integrity-table tbody tr:last-child td {
  border-bottom: none;
}

.integrity-new-count {
  color: var(--warning);
  font-size: 0.75rem;
  font-weight: 600;
}

.integrity-new-note {
  margin: 0.35rem 0 0.5rem;
  font-size: 0.78rem;
  color: var(--warning);
}

.integrity-table__mono {
  font-family: "JetBrains Mono", ui-monospace, monospace;
  overflow-wrap: anywhere;
}

.integrity-authority {
  margin: 0 0 1rem;
  padding: 0.85rem 1rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 0.5rem;
  background: var(--bg-secondary);
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.integrity-authority strong {
  display: block;
  margin-bottom: 0.2rem;
  color: var(--text-primary);
}

.integrity-authority p {
  margin: 0;
  line-height: 1.55;
}

.integrity-review-cell {
  min-width: 260px;
  vertical-align: top;
}

.integrity-badge {
  display: inline-block;
  padding: 0.15rem 0.45rem;
  border-radius: 999px;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.integrity-badge--expected {
  border: 1px solid color-mix(in srgb, var(--success) 40%, transparent);
  background: var(--success-bg);
  color: var(--success);
}

.integrity-badge--investigated {
  border: 1px solid color-mix(in srgb, var(--accent) 40%, transparent);
  background: var(--accent-bg);
  color: var(--accent);
}

.integrity-badge--escalated {
  border: 1px solid color-mix(in srgb, var(--danger) 45%, transparent);
  background: var(--danger-bg);
  color: var(--danger);
}

.integrity-review-meta {
  margin-top: 0.35rem;
  font-size: 0.72rem;
  color: var(--text-secondary);
  line-height: 1.45;
}

.integrity-review-note {
  margin: 0.35rem 0 0;
  font-size: 0.78rem;
  line-height: 1.5;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.integrity-review-form {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  min-width: 240px;
}

.integrity-review-form label {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--text-muted);
}

.integrity-review-form .form-input {
  width: 100%;
}

.integrity-confirm {
  display: flex;
  align-items: flex-start;
  gap: 0.4rem;
  font-size: 0.72rem !important;
  font-weight: 400 !important;
  line-height: 1.4;
  color: var(--text-secondary) !important;
}

.integrity-confirm input {
  margin-top: 0.15rem;
  accent-color: var(--accent);
}

.integrity-schedule {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  padding: 1rem;
  margin-bottom: 0.75rem;
}

.integrity-schedule__list {
  margin: 0.25rem 0 0.5rem;
  padding-left: 1.15rem;
  color: var(--text-secondary);
  font-size: 0.8125rem;
  line-height: 1.6;
}

.integrity-schedule__list strong {
  color: var(--text-primary);
}

.integrity-note {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.5;
  color: var(--text-muted);
}

@media (max-width: 640px) {
  .integrity-metrics {
    grid-template-columns: 1fr;
  }
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}
.section-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 1rem 0;
}
.section-desc {
  font-size: 0.8125rem;
  color: var(--text-muted);
  margin-bottom: 1.25rem;
  line-height: 1.5;
}
.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}
.btn--secondary:hover {
  background: var(--nav-label);
}
.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}
.btn--xs {
  padding: 0.25rem 0.625rem;
  font-size: 0.7rem;
  font-weight: 500;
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
.form-input--sm {
  padding: 0.45rem 0.75rem;
  font-size: 0.85rem;
}
</style>
