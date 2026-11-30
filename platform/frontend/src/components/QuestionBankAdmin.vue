<template>
  <section class="qbank" aria-labelledby="qbank-title">
    <header class="qbank__head">
      <div>
        <p class="qbank__eyebrow">Question banks</p>
        <h2 id="qbank-title">Certification-aligned practice</h2>
        <p class="qbank__intro">
          These are original exam-style items written to public certification
          objectives. The full bank, answers, explanations, and references are
          visible only to administrators. Learners receive a three-question sample
          and see the answer key after they submit.
        </p>
      </div>
      <div class="qbank__actions">
        <button type="button" class="btn btn--secondary btn--sm" :disabled="validating" @click="runValidation">
          {{ validating ? 'Checking…' : 'Run validation' }}
        </button>
      </div>
    </header>

    <div class="qbank-tabs" role="tablist" aria-label="Question bank views">
      <button
        type="button"
        role="tab"
        class="qbank-tab"
        :class="{ 'qbank-tab--active': mode === 'banks' }"
        :aria-selected="mode === 'banks'"
        @click="setMode('banks')"
      >
        Certification banks
      </button>
      <button
        type="button"
        role="tab"
        class="qbank-tab"
        :class="{ 'qbank-tab--active': mode === 'all' }"
        :aria-selected="mode === 'all'"
        @click="setMode('all')"
      >
        All questions
        <span v-if="summary.total" class="qbank-tab__count">{{ summary.total }}</span>
      </button>
    </div>

    <p v-if="loading" class="qbank-state">Loading question banks…</p>
    <p v-else-if="error" class="qbank-state qbank-state--error" role="alert">{{ error }}</p>

    <template v-else>
      <template v-if="mode === 'banks'">
      <div v-if="validation" class="qbank-validation" :class="validation.ok ? 'qbank-validation--ok' : 'qbank-validation--bad'">
        <strong>
          {{ validation.ok ? 'References and structure pass' : `${validation.errors} error(s) need review` }}
        </strong>
        <span>
          {{ validation.pathways }} pathways · {{ validation.questions }} questions ·
          reviewed {{ validation.reviewed_at || 'not recorded' }}
        </span>
        <span v-if="validation.warnings">{{ validation.warnings }} warning(s)</span>
      </div>

      <div class="qbank-layout">
        <nav class="qbank-list" aria-label="Certification pathways">
          <button
            v-for="pathway in pathways"
            :key="pathway.id"
            type="button"
            class="qbank-list__item"
            :class="{ 'qbank-list__item--active': selectedId === pathway.id }"
            :aria-current="selectedId === pathway.id ? 'true' : undefined"
            @click="selectPathway(pathway.id)"
          >
            <span class="qbank-list__name">{{ pathway.name }}</span>
            <span class="qbank-list__meta">{{ pathway.code }} · {{ pathway.question_count }} questions</span>
            <span class="qbank-list__tracks">{{ pathway.tracks.join(' · ') }}</span>
          </button>
        </nav>

        <div class="qbank-detail">
          <p v-if="detailLoading" class="qbank-state">Loading the bank…</p>
          <p v-else-if="detailError" class="qbank-state qbank-state--error" role="alert">{{ detailError }}</p>

          <template v-else-if="detail">
            <header class="qbank-detail__head">
              <div>
                <p class="qbank__eyebrow">{{ detail.code }}</p>
                <h3>{{ detail.name }}</h3>
                <p>
                  {{ detail.domains.length }} domains · {{ detail.questions.length }} questions.
                  Sample size per attempt: 3.
                </p>
              </div>
              <a :href="safeHttpUrl(detail.objectives_url)" target="_blank" rel="noopener noreferrer" class="btn btn--outline btn--xs">
                Public objectives
              </a>
            </header>

            <div class="qbank-domains">
              <span
                v-for="domain in detail.domains"
                :key="domain.id"
                class="qbank-domain"
                :class="{ 'qbank-domain--thin': domain.question_count < 2 }"
              >
                <b>{{ domain.id }}</b> {{ domain.name }}
                <template v-if="domain.weight"> · {{ domain.weight }}%</template>
                · {{ domain.question_count }} question{{ domain.question_count === 1 ? '' : 's' }}
              </span>
            </div>

            <div class="qbank-questions">
              <article v-for="question in detail.questions" :key="question.id" class="qbank-question">
                <div class="qbank-question__head">
                  <span class="qbank-question__id">{{ question.id }}</span>
                  <span class="qbank-question__domain">Domain {{ question.domain }}</span>
                  <span class="qbank-question__difficulty">{{ question.difficulty }}</span>
                </div>
                <h4>{{ question.prompt }}</h4>
                <ol class="qbank-options">
                  <li
                    v-for="(option, index) in question.options"
                    :key="option"
                    :class="{ 'qbank-option--correct': index === question.correct }"
                  >
                    <span class="qbank-option__marker">{{ index === question.correct ? 'Correct' : '—' }}</span>
                    {{ option }}
                  </li>
                </ol>
                <p class="qbank-question__explanation">{{ question.explanation }}</p>
                <p class="qbank-question__objective">
                  <span>Objective</span>{{ question.objective }}
                </p>
                <p class="qbank-question__reference">
                  <span>Reference</span>
                  <a :href="safeHttpUrl(question.reference.url)" target="_blank" rel="noopener noreferrer">
                    {{ question.reference.label || question.reference.url }}
                  </a>
                </p>
              </article>
            </div>
          </template>
        </div>
      </div>
      </template>

      <section v-else class="qbank-review" aria-labelledby="qbank-review-title">
        <header class="qbank-review__head">
          <div>
            <h3 id="qbank-review-title">All questions</h3>
            <p class="qbank__intro">
              Every prompt from certification, lab, track, and level banks with
              its correct answer. A review is stored against the current
              content; editing the question returns it to unreviewed.
            </p>
          </div>
          <button type="button" class="btn btn--secondary btn--sm" :disabled="allLoading" @click="loadAll">
            {{ allLoading ? 'Refreshing…' : 'Refresh' }}
          </button>
        </header>

        <div class="qbank-summary" role="group" aria-label="Review summary">
          <span class="qbank-summary__item"><b>{{ summary.total }}</b> total</span>
          <span class="qbank-summary__item"><b>{{ summary.reviewed }}</b> reviewed</span>
          <span class="qbank-summary__item"><b>{{ summary.unreviewed }}</b> unreviewed</span>
          <span v-if="summary.flagged" class="qbank-summary__item qbank-summary__item--warn">
            <b>{{ summary.flagged }}</b> flagged
          </span>
          <span v-if="summary.correct_first" class="qbank-summary__note">
            {{ summary.correct_first }} authored with the answer first; the API
            shuffles options for each learner, so position no longer reveals it.
          </span>
        </div>

        <div v-if="allErrors.length" class="qbank-state qbank-state--error" role="alert">
          <strong>{{ allErrors.length }} bank(s) could not be loaded.</strong>
          <ul class="qbank-errors">
            <li v-for="error in allErrors" :key="error">{{ error }}</li>
          </ul>
        </div>

        <div class="qbank-filters">
          <label class="qbank-field">
            <span>Search</span>
            <input v-model="filters.q" type="search" placeholder="Prompt, option, or key" />
          </label>
          <label class="qbank-field">
            <span>Source</span>
            <select v-model="filters.source">
              <option value="">All sources</option>
              <option v-for="option in sourceOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="qbank-field">
            <span>Status</span>
            <select v-model="filters.status">
              <option value="">All statuses</option>
              <option value="unreviewed">Unreviewed</option>
              <option value="reviewed">Reviewed</option>
              <option value="flagged">Flagged</option>
            </select>
          </label>
          <p class="qbank-filters__count" aria-live="polite">
            {{ visibleQuestions.length }} shown
          </p>
        </div>

        <p v-if="allLoading" class="qbank-state">Loading every question…</p>
        <p v-else-if="allError" class="qbank-state qbank-state--error" role="alert">{{ allError }}</p>
        <div v-else-if="!visibleQuestions.length" class="qbank-state">
          No questions match these filters.
        </div>
        <ul v-else class="qbank-review__list">
          <li
            v-for="question in visibleQuestions"
            :key="question.key"
            class="qbank-question qbank-review__item"
          >
            <div class="qbank-question__head">
              <span class="qbank-review__source">{{ sourceLabels[question.source] || question.source }}</span>
              <span class="qbank-review__ref">{{ question.source_label }}</span>
              <span class="qbank-review__status" :class="`qbank-review__status--${effectiveStatus(question)}`">
                {{ statusLabel(question) }}
              </span>
            </div>
            <h4>{{ question.prompt }}</h4>
            <ol class="qbank-options">
              <li
                v-for="(option, optionIndex) in question.options"
                :key="`${question.key}-${optionIndex}`"
                :class="{ 'qbank-option--correct': optionIndex === question.correct }"
              >
                <span class="qbank-option__marker">
                  {{ optionIndex === question.correct ? 'Correct answer' : letter(optionIndex) }}
                </span>
                {{ option }}
              </li>
            </ol>
            <p v-if="question.explanation" class="qbank-question__explanation">{{ question.explanation }}</p>
            <p class="qbank-review__meta">
              <code>{{ question.key }}</code>
              <span v-if="question.review.reviewed_by">
                Reviewed by {{ question.review.reviewed_by }} · {{ formatDate(question.review.reviewed_at) }}
              </span>
              <span v-if="question.review.changed_since_review" class="qbank-review__stale">
                Changed since review
              </span>
            </p>
            <div class="qbank-review__actions">
              <label class="qbank-field qbank-field--note">
                <span>Review note</span>
                <input
                  v-model="notes[question.key]"
                  type="text"
                  maxlength="2000"
                  placeholder="Optional note for the next reviewer"
                />
              </label>
              <div class="qbank-review__buttons">
                <button
                  type="button"
                  class="btn btn--primary btn--xs"
                  :disabled="savingKey === question.key"
                  @click="saveReview(question, 'reviewed')"
                >
                  Mark reviewed
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--xs"
                  :disabled="savingKey === question.key"
                  @click="saveReview(question, 'flagged')"
                >
                  Flag
                </button>
                <button
                  v-if="effectiveStatus(question) !== 'unreviewed'"
                  type="button"
                  class="btn btn--outline btn--xs"
                  :disabled="savingKey === question.key"
                  @click="saveReview(question, 'unreviewed')"
                >
                  Clear
                </button>
              </div>
            </div>
          </li>
        </ul>
        <p class="qbank-review__message" aria-live="polite">{{ reviewMessage }}</p>
      </section>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import axios from '../api/axios'
import { safeHttpUrl } from '../utils/url'

const loading = ref(true)
const error = ref('')
const pathways = ref([])
const validation = ref(null)
const selectedId = ref('')
const detail = ref(null)
const detailLoading = ref(false)
const detailError = ref('')
const validating = ref(false)

const mode = ref('banks')
const allLoading = ref(false)
const allError = ref('')
const allErrors = ref([])
const allLoaded = ref(false)
const allQuestions = ref([])
const savingKey = ref('')
const reviewMessage = ref('')
const filters = reactive({ q: '', source: '', status: '' })
const notes = reactive({})
const summary = ref({
  total: 0,
  reviewed: 0,
  unreviewed: 0,
  flagged: 0,
  correct_first: 0,
  by_source: {},
  by_status: {},
})

const sourceLabels = {
  certification: 'Certification',
  lab: 'Lab',
  track: 'Track',
  level: 'Level',
}
const sourceOptions = [
  { value: 'certification', label: 'Certification' },
  { value: 'lab', label: 'Lab' },
  { value: 'track', label: 'Track' },
  { value: 'level', label: 'Level' },
]
const statusLabels = {
  unreviewed: 'Unreviewed',
  reviewed: 'Reviewed',
  flagged: 'Flagged',
}

const visibleQuestions = computed(() => {
  const needle = filters.q.trim().toLowerCase()
  return allQuestions.value.filter((question) => {
    if (filters.source && question.source !== filters.source) return false
    if (filters.status && effectiveStatus(question) !== filters.status) return false
    if (!needle) return true
    return (
      question.prompt.toLowerCase().includes(needle) ||
      question.key.toLowerCase().includes(needle) ||
      question.source_label.toLowerCase().includes(needle) ||
      question.options.some((option) => option.toLowerCase().includes(needle))
    )
  })
})

function effectiveStatus(question) {
  return question.review?.status || 'unreviewed'
}

function statusLabel(question) {
  if (question.review?.changed_since_review) {
    return question.review?.status === 'flagged'
      ? 'Flagged · changed'
      : 'Changed since review'
  }
  return statusLabels[question.review?.status] || 'Unreviewed'
}

function letter(index) {
  return String.fromCharCode(65 + Math.max(0, Math.min(25, index)))
}

function formatDate(value) {
  if (!value) return ''
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleString()
}

function setMode(next) {
  mode.value = next
  if (next === 'all' && !allLoaded.value) loadAll()
}

async function loadAll() {
  allLoading.value = true
  allError.value = ''
  try {
    const response = await axios.get('/admin/question-banks/all')
    allQuestions.value = response.data.questions || []
    allErrors.value = response.data.errors || []
    summary.value = { ...summary.value, ...(response.data.summary || {}) }
    allLoaded.value = true
    for (const question of allQuestions.value) {
      notes[question.key] = question.review?.note || ''
    }
  } catch (e) {
    allError.value =
      e.response?.data?.detail || 'Could not load the question bank.'
  } finally {
    allLoading.value = false
  }
}

async function saveReview(question, status) {
  savingKey.value = question.key
  reviewMessage.value = ''
  try {
    const response = await axios.post('/admin/question-banks/reviews', {
      key: question.key,
      status,
      note: notes[question.key] || '',
      content_hash: question.content_hash,
    })
    Object.assign(question, response.data)
    notes[question.key] = response.data.review?.note || ''
    recomputeSummary()
    reviewMessage.value = `${sourceLabels[response.data.source] || 'Question'} saved as ${(
      statusLabels[response.data.review?.status] || 'unreviewed'
    ).toLowerCase()}.`
  } catch (e) {
    reviewMessage.value = e.response?.data?.detail || 'Could not save the review.'
  } finally {
    savingKey.value = ''
  }
}

function recomputeSummary() {
  const byStatus = {}
  const bySource = {}
  for (const question of allQuestions.value) {
    const status = effectiveStatus(question)
    byStatus[status] = (byStatus[status] || 0) + 1
    bySource[question.source] = (bySource[question.source] || 0) + 1
  }
  summary.value = {
    ...summary.value,
    by_status: byStatus,
    by_source: bySource,
    reviewed: byStatus.reviewed || 0,
    unreviewed: byStatus.unreviewed || 0,
    flagged: byStatus.flagged || 0,
  }
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const response = await axios.get('/admin/question-banks')
    pathways.value = response.data.pathways || []
    validation.value = response.data.validation || null
    if (pathways.value.length) {
      await selectPathway(pathways.value[0].id)
    }
  } catch (e) {
    error.value =
      e.response?.data?.detail ||
      'Could not load question banks. Administrator access is required.'
  } finally {
    loading.value = false
  }
}

async function selectPathway(pathwayId) {
  selectedId.value = pathwayId
  detailLoading.value = true
  detailError.value = ''
  detail.value = null
  try {
    const response = await axios.get(`/admin/question-banks/${pathwayId}`)
    detail.value = response.data
  } catch (e) {
    detailError.value = e.response?.data?.detail || 'Could not load this question bank.'
  } finally {
    detailLoading.value = false
  }
}

async function runValidation() {
  validating.value = true
  try {
    const response = await axios.post('/admin/question-banks/validate')
    validation.value = response.data
    if (detail.value) {
      detail.value.validation = response.data
    }
  } catch (e) {
    error.value = e.response?.data?.detail || 'Validation failed.'
  } finally {
    validating.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.qbank {
  display: grid;
  gap: 0.8rem;
}

.qbank__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem 1.1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background:
    radial-gradient(circle at 100% 0%, var(--accent-bg), transparent 55%),
    var(--bg-secondary);
}

.qbank__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--text-muted);
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.qbank__head h2 {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.1rem;
  font-weight: 750;
}

.qbank__intro {
  max-width: 60rem;
  margin: 0.3rem 0 0;
  color: var(--text-secondary);
  font-size: 0.76rem;
  line-height: 1.5;
}

.qbank__actions {
  flex: 0 0 auto;
}

.qbank-state {
  margin: 0;
  padding: 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.76rem;
}

.qbank-state--error {
  border-color: var(--danger);
  color: var(--danger);
}

.qbank-validation {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem 0.8rem;
  padding: 0.55rem 0.7rem;
  border-radius: 8px;
  font-size: 0.68rem;
}

.qbank-validation--ok {
  border: 1px solid var(--success);
  background: var(--success-bg);
  color: var(--text-primary);
}

.qbank-validation--bad {
  border: 1px solid var(--danger);
  background: var(--danger-bg);
  color: var(--text-primary);
}

.qbank-validation span {
  color: var(--text-secondary);
}

.qbank-layout {
  display: grid;
  grid-template-columns: minmax(220px, 0.32fr) minmax(0, 1fr);
  gap: 0.7rem;
  align-items: start;
}

.qbank-list {
  display: grid;
  gap: 0.35rem;
}

.qbank-list__item {
  display: grid;
  gap: 0.1rem;
  padding: 0.5rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.qbank-list__item:hover {
  border-color: var(--accent);
}

.qbank-list__item:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.qbank-list__item--active {
  border-color: var(--accent);
  background: var(--accent-bg);
}

.qbank-list__name {
  color: var(--text-primary);
  font-size: 0.74rem;
  font-weight: 650;
}

.qbank-list__meta {
  color: var(--text-muted);
  font-size: 0.6rem;
}

.qbank-list__tracks {
  color: var(--text-muted);
  font-size: 0.56rem;
  line-height: 1.35;
}

.qbank-detail {
  min-width: 0;
}

.qbank-detail__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.qbank-detail__head h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.95rem;
  font-weight: 700;
}

.qbank-detail__head p {
  margin: 0.2rem 0 0;
  color: var(--text-muted);
  font-size: 0.66rem;
}

.qbank-domains {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  margin: 0.55rem 0;
}

.qbank-domain {
  padding: 0.16rem 0.4rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 0.58rem;
}

.qbank-domain b {
  color: var(--accent-text);
}

.qbank-domain--thin {
  background: #fef3c7;
  color: #92400e;
}

.qbank-questions {
  display: grid;
  gap: 0.55rem;
}

.qbank-question {
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.qbank-question__head {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.6rem;
  color: var(--text-muted);
  font-size: 0.58rem;
}

.qbank-question__id {
  color: var(--accent-text);
  font-family: "JetBrains Mono", ui-monospace, monospace;
}

.qbank-question__difficulty {
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.qbank-question h4 {
  margin: 0.3rem 0 0.45rem;
  color: var(--text-primary);
  font-size: 0.78rem;
  font-weight: 650;
  line-height: 1.45;
}

.qbank-options {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.2rem;
}

.qbank-options li {
  display: flex;
  gap: 0.4rem;
  padding: 0.25rem 0.4rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-secondary);
  font-size: 0.68rem;
  line-height: 1.4;
}

.qbank-option--correct {
  border-color: var(--success) !important;
  background: var(--success-bg);
  color: var(--text-primary) !important;
}

.qbank-option__marker {
  flex: 0 0 44px;
  color: var(--text-muted);
  font-size: 0.54rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.qbank-option--correct .qbank-option__marker {
  color: var(--success);
}

.qbank-question__explanation {
  margin: 0.45rem 0 0;
  color: var(--text-secondary);
  font-size: 0.68rem;
  line-height: 1.45;
}

.qbank-question__objective,
.qbank-question__reference {
  margin: 0.3rem 0 0;
  color: var(--text-muted);
  font-size: 0.6rem;
  line-height: 1.4;
}

.qbank-question__objective span,
.qbank-question__reference span {
  display: block;
  color: var(--text-muted);
  font-size: 0.54rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.qbank-question__reference a {
  color: var(--accent-text);
  overflow-wrap: anywhere;
}

@media (max-width: 900px) {
  .qbank-layout {
    grid-template-columns: minmax(0, 1fr);
  }

  .qbank-list {
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  }
}

@media (max-width: 640px) {
  .qbank__head,
  .qbank-detail__head {
    flex-direction: column;
  }
}

.qbank-tabs {
  display: flex;
  gap: 0.2rem;
  width: fit-content;
  padding: 0.2rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.qbank-tab {
  padding: 0.35rem 0.65rem;
  border: 1px solid transparent;
  border-radius: 7px;
  background: transparent;
  color: var(--text-secondary);
  font: inherit;
  font-size: 0.7rem;
  font-weight: 650;
  cursor: pointer;
}

.qbank-tab:hover {
  color: var(--text-primary);
}

.qbank-tab:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.qbank-tab--active {
  border-color: var(--accent);
  background: var(--accent-bg);
  color: var(--text-primary);
}

.qbank-tab__count {
  margin-left: 0.2rem;
  padding: 0 0.3rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 0.58rem;
}

.qbank-review {
  display: grid;
  gap: 0.6rem;
}

.qbank-review__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.75rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}

.qbank-review__head h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.95rem;
  font-weight: 700;
}

.qbank-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.3rem 0.75rem;
  padding: 0.45rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.66rem;
}

.qbank-summary__item b {
  color: var(--text-primary);
}

.qbank-summary__item--warn,
.qbank-summary__item--warn b {
  color: var(--warning-text);
}

.qbank-summary__note {
  flex-basis: 100%;
  color: var(--text-muted);
  font-size: 0.6rem;
  line-height: 1.4;
}

.qbank-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 0.5rem;
}

.qbank-field {
  display: grid;
  gap: 0.15rem;
  color: var(--text-muted);
  font-size: 0.6rem;
}

.qbank-field > span {
  font-size: 0.54rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.qbank-field input,
.qbank-field select {
  padding: 0.35rem 0.45rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font: inherit;
  font-size: 0.72rem;
}

.qbank-field input:focus-visible,
.qbank-field select:focus-visible {
  border-color: var(--accent);
  outline: 2px solid var(--accent);
  outline-offset: 1px;
}

.qbank-filters__count {
  margin: 0 0 0.2rem auto;
  color: var(--text-muted);
  font-size: 0.62rem;
}

.qbank-review__list {
  display: grid;
  gap: 0.55rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.qbank-review__source {
  color: var(--accent-text);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.qbank-review__ref {
  color: var(--text-muted);
}

.qbank-review__status {
  margin-left: auto;
  padding: 0.1rem 0.35rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  font-size: 0.54rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.qbank-review__status--reviewed {
  border-color: var(--success);
  background: var(--success-bg);
  color: var(--success);
}

.qbank-review__status--flagged {
  border-color: var(--warning);
  background: var(--warning-bg);
  color: var(--warning-text);
}

.qbank-review__status--unreviewed {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}

.qbank-review__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.6rem;
  margin: 0.35rem 0 0;
  color: var(--text-muted);
  font-size: 0.58rem;
}

.qbank-review__meta code {
  color: var(--accent-text);
  font-family: "JetBrains Mono", ui-monospace, monospace;
  overflow-wrap: anywhere;
}

.qbank-review__stale {
  color: var(--warning-text);
  font-weight: 700;
}

.qbank-review__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 0.4rem;
  margin-top: 0.5rem;
}

.qbank-field--note {
  flex: 1 1 16rem;
}

.qbank-review__buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
}

.qbank-review__message {
  min-height: 1.1rem;
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.64rem;
}

.qbank-errors {
  margin: 0.3rem 0 0;
  padding-left: 1.1rem;
  color: var(--text-secondary);
  font-size: 0.64rem;
  line-height: 1.45;
}

@media (max-width: 640px) {
  .qbank-review__head {
    flex-direction: column;
  }

  .qbank-filters__count {
    margin-left: 0;
  }
}
</style>
