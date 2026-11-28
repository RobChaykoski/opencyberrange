<template>
  <main class="queue-page">
    <header class="queue-page__head">
      <div>
        <p class="queue-page__eyebrow">Instructor grading</p>
        <h1>{{ lab?.name || 'Submission queue' }}</h1>
        <p class="queue-page__intro">
          Submitted notebooks for this exercise. Drafts stay private to the
          learner, and every grade or regrade is recorded in the audit log.
        </p>
      </div>
      <button
        type="button"
        class="btn btn--secondary btn--sm"
        :disabled="loading"
        @click="load"
      >
        {{ loading ? 'Loading...' : 'Refresh queue' }}
      </button>
    </header>

    <p v-if="loading && !submissions.length" class="queue-page__empty" role="status">
      Loading submissions...
    </p>
    <p v-else-if="error" class="form-error" role="alert">{{ error }}</p>

    <template v-else>
      <p v-if="message" class="queue-page__message" role="status">{{ message }}</p>

      <div class="queue-page__layout">
        <aside class="queue-page__list" aria-label="Learner submissions">
          <div class="queue-page__list-head">
            <h2>Learners</h2>
            <span class="queue-page__count">{{ submissions.length }}</span>
          </div>

          <p v-if="!submissions.length" class="queue-page__empty">
            No learner has submitted this exercise yet.
          </p>
          <ul v-else class="queue-page__items">
            <li v-for="row in submissions" :key="row.id">
              <button
                type="button"
                class="queue-page__item"
                :class="{ 'queue-page__item--active': row.id === selectedId }"
                :aria-current="row.id === selectedId ? 'true' : undefined"
                @click="selectSubmission(row.id)"
              >
                <span class="queue-page__item-top">
                  <strong>{{ learnerName(row) }}</strong>
                  <span class="queue-page__status" :class="`queue-page__status--${row.status}`">
                    {{ statusLabel(row.status) }}
                  </span>
                </span>
                <span class="queue-page__item-meta">
                  Attempt {{ row.attempt_count || 0 }}
                  <template v-if="row.score != null"> · {{ row.score }}/100</template>
                </span>
                <span v-if="row.submitted_at" class="queue-page__item-meta">
                  {{ formatDate(row.submitted_at) }}
                </span>
              </button>
            </li>
          </ul>
        </aside>

        <section class="queue-page__detail" aria-label="Submission detail">
          <p v-if="!selected" class="queue-page__empty">
            Select a learner to read the notebook and record a grade.
          </p>

          <template v-else>
            <header class="queue-page__detail-head">
              <div>
                <h2>{{ learnerName(selected) }}</h2>
                <p class="queue-page__note">
                  Attempt {{ selected.attempt_count || 0 }}
                  <template v-if="selected.submitted_at">
                    · submitted {{ formatDate(selected.submitted_at) }}
                  </template>
                </p>
              </div>
              <span class="queue-page__status" :class="`queue-page__status--${selected.status}`">
                {{ statusLabel(selected.status) }}
              </span>
            </header>

            <dl class="queue-page__meta">
              <div>
                <dt>Verdict</dt>
                <dd>{{ selected.verdict || '—' }}</dd>
              </div>
              <div>
                <dt>Confidence</dt>
                <dd>{{ selected.confidence || '—' }}</dd>
              </div>
              <div>
                <dt>Score</dt>
                <dd>{{ selected.score != null ? `${selected.score} / 100` : 'Not graded' }}</dd>
              </div>
              <div>
                <dt>Graded</dt>
                <dd>{{ formatDate(selected.graded_at) }}</dd>
              </div>
            </dl>

            <section class="queue-page__block" aria-labelledby="queue-rubric">
              <h3 id="queue-rubric">Rubric</h3>
              <ul v-if="criteria.length" class="queue-page__rubric">
                <li v-for="(criterion, index) in criteria" :key="index">
                  {{ criterionText(criterion) }}
                </li>
              </ul>
              <p v-else class="queue-page__note">
                This exercise does not declare <code>assessment_criteria</code>.
              </p>
            </section>

            <section class="queue-page__block" aria-labelledby="queue-notebook">
              <h3 id="queue-notebook">Notebook</h3>
              <p v-if="!hasNotebook" class="queue-page__note">
                No notebook was submitted.
              </p>
              <dl v-else class="queue-page__notebook">
                <div>
                  <dt>Finding</dt>
                  <dd>{{ notebookText('finding') }}</dd>
                </div>
                <div>
                  <dt>Evidence</dt>
                  <dd>{{ notebookText('evidence') }}</dd>
                </div>
                <div>
                  <dt>Alternative explanation</dt>
                  <dd>{{ notebookText('alternative_explanation') }}</dd>
                </div>
                <div>
                  <dt>Recommended response</dt>
                  <dd>{{ notebookText('recommended_response') }}</dd>
                </div>
              </dl>
              <ul
                v-if="selected.report_questions?.length"
                class="queue-page__questions"
              >
                <li v-for="(question, index) in selected.report_questions" :key="index">
                  {{ question }}
                </li>
              </ul>
            </section>

            <section class="queue-page__block" aria-labelledby="queue-timeline">
              <h3 id="queue-timeline">Timeline</h3>
              <p v-if="!timeline.length" class="queue-page__note">
                No timeline rows were submitted.
              </p>
              <table v-else class="queue-page__table">
                <thead>
                  <tr>
                    <th scope="col">Time</th>
                    <th scope="col">Event</th>
                    <th scope="col">Evidence</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in timeline" :key="index">
                    <td>{{ row.time || '—' }}</td>
                    <td>{{ row.event || '—' }}</td>
                    <td>{{ row.evidence || '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </section>

            <section class="queue-page__block" aria-labelledby="queue-findings">
              <h3 id="queue-findings">Findings</h3>
              <p v-if="!findings.length" class="queue-page__note">
                No findings were submitted.
              </p>
              <table v-else class="queue-page__table">
                <thead>
                  <tr>
                    <th scope="col">Finding</th>
                    <th scope="col">Severity</th>
                    <th scope="col">Evidence</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in findings" :key="index">
                    <td>{{ row.finding || '—' }}</td>
                    <td>{{ row.severity || '—' }}</td>
                    <td>{{ row.evidence || '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </section>

            <section class="queue-page__block" aria-labelledby="queue-detection">
              <h3 id="queue-detection">Detection</h3>
              <pre v-if="selected.detection_text" class="queue-page__detection">{{ selected.detection_text }}</pre>
              <p v-else class="queue-page__note">No detection rule was submitted.</p>
            </section>

            <section class="queue-page__block" aria-labelledby="queue-mapping">
              <h3 id="queue-mapping">ATT&amp;CK mapping</h3>
              <p v-if="!mapping.length" class="queue-page__note">
                No ATT&amp;CK rows were submitted.
              </p>
              <table v-else class="queue-page__table">
                <thead>
                  <tr>
                    <th scope="col">Tactic</th>
                    <th scope="col">Technique</th>
                    <th scope="col">Objective</th>
                    <th scope="col">Impact</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in mapping" :key="index">
                    <td>{{ row.tactic || '—' }}</td>
                    <td>{{ row.technique || '—' }}</td>
                    <td>{{ row.objective || '—' }}</td>
                    <td>{{ row.impact || '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </section>

            <section class="queue-page__block queue-page__grade" aria-labelledby="queue-grade">
              <h3 id="queue-grade">
                {{ selected.status === 'graded' ? 'Regrade' : 'Grade' }}
              </h3>
              <p v-if="selected.status === 'graded'" class="queue-page__note">
                This attempt is graded. A regrade overwrites the score and writes
                a new audit entry.
              </p>
              <div class="queue-page__grade-grid">
                <label class="queue-page__field">
                  <span class="form-label">Score (0–100)</span>
                  <input
                    v-model.number="score"
                    class="form-input"
                    type="number"
                    min="0"
                    max="100"
                    data-field="score"
                  />
                </label>
                <label class="queue-page__field">
                  <span class="form-label">Verdict override (optional)</span>
                  <input
                    v-model="verdictOverride"
                    class="form-input"
                    type="text"
                    maxlength="64"
                    data-field="verdict-override"
                    placeholder="Leave blank to keep the learner's verdict"
                  />
                </label>
              </div>
              <label class="queue-page__field">
                <span class="form-label">Feedback</span>
                <textarea
                  v-model="feedback"
                  class="form-input"
                  rows="4"
                  data-field="feedback"
                  placeholder="What was strong, what was missing, and what to read next."
                ></textarea>
              </label>
              <p v-if="actionError" class="form-error" role="alert">{{ actionError }}</p>
              <div>
                <button
                  type="button"
                  class="btn btn--primary"
                  :disabled="!canGrade || grading"
                  @click="submitGrade"
                >
                  {{ grading
                    ? 'Saving...'
                    : selected.status === 'graded'
                      ? 'Regrade'
                      : 'Grade' }}
                </button>
              </div>
            </section>
          </template>
        </section>
      </div>
    </template>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import axios from '../api/axios'

const route = useRoute()
const labId = computed(() => Number(route.params.labId || 0))

const lab = ref(null)
const submissions = ref([])
const selectedId = ref(null)
const loading = ref(false)
const grading = ref(false)
const error = ref('')
const actionError = ref('')
const message = ref('')
const score = ref(null)
const feedback = ref('')
const verdictOverride = ref('')

const selected = computed(
  () => submissions.value.find((row) => row.id === selectedId.value) || null
)
const criteria = computed(() =>
  Array.isArray(lab.value?.assessment_criteria) ? lab.value.assessment_criteria : []
)
const timeline = computed(() => rows(selected.value?.timeline))
const findings = computed(() => rows(selected.value?.findings))
const mapping = computed(() => rows(selected.value?.attack_mapping))
const hasNotebook = computed(() => {
  const notebook = selected.value?.notebook
  if (!notebook || typeof notebook !== 'object' || Array.isArray(notebook)) return false
  return Object.values(notebook).some((value) => String(value || '').trim())
})
const canGrade = computed(() => {
  if (!selected.value || selected.value.status === 'draft') return false
  if (score.value === null || score.value === '') return false
  const value = Number(score.value)
  return Number.isFinite(value) && value >= 0 && value <= 100
})

function rows(value) {
  return Array.isArray(value) ? value : []
}

function apiDetail(err, fallback) {
  const detail = err?.response?.data?.detail
  return typeof detail === 'string' && detail ? detail : fallback
}

function statusLabel(status) {
  if (!status) return 'Unknown'
  return status.charAt(0).toUpperCase() + status.slice(1)
}

function learnerName(row) {
  return row?.display_name || row?.username || `Learner ${row?.user_id ?? '—'}`
}

function notebookText(key) {
  const notebook = selected.value?.notebook
  if (!notebook || typeof notebook !== 'object') return '—'
  return notebook[key] || '—'
}

function criterionText(criterion) {
  if (typeof criterion === 'string') return criterion
  if (criterion && typeof criterion === 'object') {
    return criterion.criterion || criterion.description || criterion.name || JSON.stringify(criterion)
  }
  return String(criterion)
}

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}

function selectSubmission(id) {
  selectedId.value = id
  const row = selected.value
  score.value = row?.score ?? null
  feedback.value = row?.feedback || ''
  verdictOverride.value = ''
  actionError.value = ''
  message.value = ''
}

async function load() {
  if (!Number.isInteger(labId.value) || labId.value <= 0) {
    error.value = 'This queue link is missing a lab id.'
    return
  }
  loading.value = true
  error.value = ''
  try {
    const { data } = await axios.get(`/admin/labs/${labId.value}/submissions`)
    lab.value = data?.lab || null
    submissions.value = Array.isArray(data?.submissions) ? data.submissions : []
    if (!submissions.value.some((row) => row.id === selectedId.value)) {
      selectedId.value = null
      if (submissions.value.length) selectSubmission(submissions.value[0].id)
    }
  } catch (err) {
    error.value = apiDetail(err, 'Could not load the submission queue.')
  } finally {
    loading.value = false
  }
}

async function submitGrade() {
  if (!selected.value || !canGrade.value || grading.value) return
  const regrade = selected.value.status === 'graded'
  grading.value = true
  actionError.value = ''
  message.value = ''
  try {
    const { data } = await axios.post(`/admin/submissions/${selected.value.id}/grade`, {
      score: Number(score.value),
      feedback: feedback.value.trim() || null,
      verdict_override: verdictOverride.value.trim() || null,
    })
    const index = submissions.value.findIndex((row) => row.id === data.id)
    if (index >= 0) submissions.value[index] = data
    selectedId.value = data.id
    score.value = data.score ?? null
    feedback.value = data.feedback || ''
    verdictOverride.value = ''
    message.value = regrade ? 'Grade updated.' : 'Grade recorded.'
  } catch (err) {
    actionError.value = apiDetail(err, 'Could not save the grade.')
  } finally {
    grading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.queue-page {
  display: grid;
  gap: 1rem;
  padding: 1.5rem;
  max-width: 1400px;
  margin: 0 auto;
}

.queue-page__head {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  align-items: start;
}

.queue-page__eyebrow {
  margin: 0 0 0.25rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
}

.queue-page__head h1,
.queue-page__detail h2 {
  margin: 0;
}

.queue-page__intro,
.queue-page__note {
  color: var(--text-muted);
}

.queue-page__intro {
  margin: 0.35rem 0 0;
  max-width: 46rem;
}

.queue-page__layout {
  display: grid;
  grid-template-columns: minmax(260px, 340px) 1fr;
  gap: 1rem;
  align-items: start;
}

.queue-page__list,
.queue-page__detail {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 0.8rem;
  padding: 1rem;
}

.queue-page__list-head,
.queue-page__detail-head {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  align-items: center;
}

.queue-page__list-head h2 {
  margin: 0 0 0.5rem;
  font-size: 1rem;
}

.queue-page__count {
  display: inline-grid;
  place-items: center;
  min-width: 1.8rem;
  height: 1.8rem;
  border-radius: 999px;
  background: var(--accent-bg);
  color: var(--accent);
  font-weight: 700;
}

.queue-page__items {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.5rem;
}

.queue-page__item {
  width: 100%;
  display: grid;
  gap: 0.25rem;
  text-align: left;
  padding: 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 0.6rem;
  background: transparent;
  cursor: pointer;
}

.queue-page__item--active {
  border-color: var(--accent);
  background: var(--accent-bg);
}

.queue-page__item-top {
  display: flex;
  justify-content: space-between;
  gap: 0.5rem;
  align-items: center;
}

.queue-page__item-meta {
  color: var(--text-muted);
  font-size: 0.82rem;
}

.queue-page__status {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  background: #e2e8f0;
  color: #334155;
}

.queue-page__status--submitted {
  background: #fef3c7;
  color: #92400e;
}

.queue-page__status--graded {
  background: #dcfce7;
  color: #166534;
}

.queue-page__meta {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 0.75rem;
  margin: 1rem 0;
}

.queue-page__meta dt,
.queue-page__notebook dt {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}

.queue-page__meta dd,
.queue-page__notebook dd {
  margin: 0.15rem 0 0;
  word-break: break-word;
}

.queue-page__block {
  border-top: 1px solid var(--border-color);
  padding-top: 1rem;
  margin-top: 1rem;
}

.queue-page__block h3 {
  margin: 0 0 0.5rem;
  font-size: 0.95rem;
}

.queue-page__rubric {
  margin: 0;
  padding-left: 1.2rem;
  display: grid;
  gap: 0.3rem;
  color: var(--text-secondary);
  font-size: 0.88rem;
}

.queue-page__notebook {
  display: grid;
  gap: 0.75rem;
  margin: 0;
}

.queue-page__notebook dd {
  white-space: pre-wrap;
  line-height: 1.5;
}

.queue-page__questions {
  margin: 0.75rem 0 0;
  padding-left: 1.2rem;
  color: var(--text-muted);
  font-size: 0.84rem;
  display: grid;
  gap: 0.25rem;
}

.queue-page__table {
  width: 100%;
  border-collapse: collapse;
}

.queue-page__table th,
.queue-page__table td {
  text-align: left;
  padding: 0.5rem 0.4rem;
  border-bottom: 1px solid var(--border-color);
  vertical-align: top;
  font-size: 0.86rem;
}

.queue-page__table th {
  color: var(--text-muted);
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.queue-page__detection {
  margin: 0;
  padding: 0.75rem;
  border-radius: 0.5rem;
  background: var(--bg-tertiary);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.8rem;
  white-space: pre-wrap;
  word-break: break-word;
}

.queue-page__grade-grid {
  display: grid;
  grid-template-columns: 10rem 1fr;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.queue-page__field {
  display: grid;
  gap: 0.3rem;
}

.queue-page__grade .btn {
  margin-top: 0.75rem;
}

.queue-page__message {
  margin: 0;
  color: #166534;
  background: #dcfce7;
  border-radius: 0.5rem;
  padding: 0.6rem 0.8rem;
}

.queue-page__empty {
  color: var(--text-muted);
  padding: 0.75rem 0;
}

@media (max-width: 900px) {
  .queue-page {
    padding: 0.9rem;
  }

  .queue-page__layout,
  .queue-page__grade-grid {
    grid-template-columns: 1fr;
  }
}
</style>
