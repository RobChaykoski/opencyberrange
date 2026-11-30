<template>
  <main class="submission-page">
    <header class="submission-page__head">
      <div>
        <p class="submission-page__eyebrow">Evidence notebook</p>
        <h1>Exercise submission</h1>
        <p class="submission-page__intro">
          Record what you did and what the evidence shows. A valid flag proves
          the sample is solvable; this notebook is what an instructor assesses.
        </p>
      </div>
      <div class="submission-page__meta">
        <button type="button" class="btn btn--secondary btn--sm" @click="goBack">
          ← Back to exercise
        </button>
        <span class="submission-page__status" :class="`submission-page__status--${status}`">
          {{ statusLabel }}
        </span>
        <span class="submission-page__attempt">
          Attempt {{ submission?.attempt_count || 0 }}
        </span>
      </div>
    </header>

    <p v-if="state === 'loading'" class="submission-page__empty" role="status">
      Loading the exercise requirements...
    </p>

    <p v-else-if="state === 'error'" class="form-error" role="alert">{{ error }}</p>

    <template v-else>
      <p
        v-if="flagOnly"
        class="submission-page__notice"
        role="status"
      >
        This exercise is graded by its flag. The notebook below is optional and
        is not part of the score.
      </p>

      <section
        v-if="submission?.status === 'graded'"
        class="submission-page__grade"
        aria-label="Grade"
      >
        <p>
          Score
          <strong>{{ submission.score ?? '—' }}</strong>
          / 100
        </p>
        <p v-if="submission.feedback">{{ submission.feedback }}</p>
        <p class="submission-page__note">
          Graded submissions are read-only. Ask your instructor if you need a
          regrade.
        </p>
      </section>

      <p v-else-if="submission?.status === 'submitted'" class="submission-page__notice">
        Submitted after attempt {{ submission.attempt_count }}. You can keep
        editing, but saving starts a new draft.
      </p>

      <p v-if="message" class="submission-page__message" role="status">{{ message }}</p>
      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <form class="submission-page__form" @submit.prevent="saveDraft">
        <fieldset class="submission-page__fieldset" :disabled="!canEdit">
          <section class="submission-page__section" aria-labelledby="submission-verdict">
            <h2 id="submission-verdict">Verdict</h2>
            <div class="submission-page__grid">
              <label class="submission-page__field">
                <span class="form-label">Verdict</span>
                <input
                  v-model="form.verdict"
                  class="form-input"
                  type="text"
                  maxlength="64"
                  data-field="verdict"
                  placeholder="e.g. phishing, production-host, critical"
                />
                <small class="form-hint">
                  One or two words: what is this? Example: phishing, compromised
                  web server, benign scan.
                </small>
              </label>
              <label class="submission-page__field">
                <span class="form-label">Confidence</span>
                <select v-model="form.confidence" class="form-input" data-field="confidence">
                  <option value="">Not set</option>
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
              </label>
            </div>
          </section>

          <section class="submission-page__section" aria-labelledby="submission-notebook">
            <div class="submission-page__section-head">
              <h2 id="submission-notebook">Notebook</h2>
              <span v-if="isRequired('notebook')" class="submission-page__required">Required</span>
            </div>

            <ul v-if="requirements.report_questions.length" class="submission-page__questions">
              <li v-for="(question, index) in requirements.report_questions" :key="index">
                {{ question }}
              </li>
            </ul>

            <div class="submission-page__grid">
              <label class="submission-page__field submission-page__field--wide">
                <span class="form-label">Finding</span>
                <textarea
                  v-model="form.notebook.finding"
                  class="form-input"
                  rows="3"
                  data-field="notebook-finding"
                  placeholder="What happened, in one or two sentences?"
                ></textarea>
                <small class="form-hint">
                  Example: the attachment spawned a JavaScript loader that
                  resolved c2.example.test and fetched a second stage.
                </small>
              </label>
              <label class="submission-page__field submission-page__field--wide">
                <span class="form-label">Evidence</span>
                <textarea
                  v-model="form.notebook.evidence"
                  class="form-input"
                  rows="3"
                  data-field="notebook-evidence"
                  placeholder="The artifacts, commands, or observations that support the finding."
                ></textarea>
                <small class="form-hint">
                  Name the exact artifact: a command and its output, a log line,
                  a packet frame, a file path, or a SHA-256.
                </small>
              </label>
              <label class="submission-page__field submission-page__field--wide">
                <span class="form-label">Alternative explanation</span>
                <textarea
                  v-model="form.notebook.alternative_explanation"
                  class="form-input"
                  rows="3"
                  data-field="notebook-alternative"
                  placeholder="What else could explain the same evidence?"
                ></textarea>
                <small class="form-hint">
                  Give the most plausible benign explanation, then say what
                  rules it out. Example: a scanner test, ruled out because the
                  source was a user document.
                </small>
              </label>
              <label class="submission-page__field submission-page__field--wide">
                <span class="form-label">Recommended response</span>
                <textarea
                  v-model="form.notebook.recommended_response"
                  class="form-input"
                  rows="3"
                  data-field="notebook-response"
                  placeholder="What should happen next, and why?"
                ></textarea>
                <small class="form-hint">
                  One action and the control it enforces. Example: isolate the
                  host, block the domain at the proxy, and preserve the image.
                </small>
              </label>
            </div>
          </section>

          <section class="submission-page__section" aria-labelledby="submission-timeline">
            <div class="submission-page__section-head">
              <h2 id="submission-timeline">Timeline</h2>
              <span v-if="isRequired('timeline')" class="submission-page__required">Required</span>
            </div>
            <p class="form-hint">
              One row per observable event. Copy the timestamp from the log or
              artifact; ISO dates and HH:MM:SS are both fine. Use Now when you
              are recording something as it happens.
            </p>
            <p v-if="!form.timeline.length" class="submission-page__empty">
              No timeline rows yet.
            </p>
            <div
              v-for="(row, index) in form.timeline"
              :key="`timeline-${index}`"
              class="submission-page__row"
            >
              <label class="submission-page__field">
                <span class="form-label">Time</span>
                <span class="submission-page__time">
                  <input
                    v-model="row.time"
                    class="form-input"
                    type="text"
                    placeholder="2026-11-29 14:32:07"
                    data-field="timeline-time"
                  />
                  <button
                    type="button"
                    class="btn btn--secondary btn--sm"
                    title="Insert the current local time"
                    @click="setNow(row)"
                  >
                    Now
                  </button>
                </span>
              </label>
              <label class="submission-page__field">
                <span class="form-label">Event</span>
                <input
                  v-model="row.event"
                  class="form-input"
                  type="text"
                  placeholder="What happened at this time"
                  data-field="timeline-event"
                />
              </label>
              <label class="submission-page__field">
                <span class="form-label">Evidence</span>
                <input
                  v-model="row.evidence"
                  class="form-input"
                  type="text"
                  placeholder="Log line, pcap frame, or file"
                  data-field="timeline-evidence"
                />
              </label>
              <button
                type="button"
                class="btn btn--danger btn--sm submission-page__remove"
                @click="removeRow('timeline', index)"
              >
                Remove
              </button>
            </div>
            <button type="button" class="btn btn--secondary btn--sm" @click="addRow('timeline')">
              Add timeline row
            </button>
          </section>

          <section class="submission-page__section" aria-labelledby="submission-findings">
            <div class="submission-page__section-head">
              <h2 id="submission-findings">Findings</h2>
            </div>
            <p class="form-hint">
              One row per issue. Severity is your judgement; evidence is the
              artifact that proves it.
            </p>
            <p v-if="!form.findings.length" class="submission-page__empty">
              No findings recorded yet.
            </p>
            <div
              v-for="(row, index) in form.findings"
              :key="`finding-${index}`"
              class="submission-page__row"
            >
              <label class="submission-page__field">
                <span class="form-label">Finding</span>
                <input
                  v-model="row.finding"
                  class="form-input"
                  type="text"
                  placeholder="e.g. credentials stored in a world-readable backup"
                  data-field="finding-finding"
                />
              </label>
              <label class="submission-page__field">
                <span class="form-label">Severity</span>
                <input
                  v-model="row.severity"
                  class="form-input"
                  type="text"
                  placeholder="low, medium, high, critical"
                  data-field="finding-severity"
                />
              </label>
              <label class="submission-page__field">
                <span class="form-label">Evidence</span>
                <input v-model="row.evidence" class="form-input" type="text" data-field="finding-evidence" />
              </label>
              <button
                type="button"
                class="btn btn--danger btn--sm submission-page__remove"
                @click="removeRow('findings', index)"
              >
                Remove
              </button>
            </div>
            <button type="button" class="btn btn--secondary btn--sm" @click="addRow('findings')">
              Add finding
            </button>
          </section>

          <section class="submission-page__section" aria-labelledby="submission-detection">
            <div class="submission-page__section-head">
              <h2 id="submission-detection">Detection</h2>
              <span v-if="isRequired('detection_text')" class="submission-page__required">Required</span>
            </div>
            <label class="submission-page__field">
              <span class="form-label">Detection rule or query</span>
              <textarea
                v-model="form.detection_text"
                class="form-input submission-page__code"
                rows="6"
                data-field="detection"
                placeholder="Sigma, Suricata, Zeek, or the query you would ship."
              ></textarea>
              <small class="form-hint">
                Include the field or selector the rule matches and one benign
                case it should not alert on. A short rule is better than a list.
              </small>
            </label>
          </section>

          <section class="submission-page__section" aria-labelledby="submission-mapping">
            <div class="submission-page__section-head">
              <h2 id="submission-mapping">ATT&amp;CK mapping</h2>
              <span v-if="isRequired('attack_mapping')" class="submission-page__required">Required</span>
            </div>
            <p class="form-hint">
              Use the technique ID and the tactic name. The ID is checked against
              the bundled MITRE ATT&amp;CK Enterprise catalog when you submit.
              Open the Navigator to research a technique.
            </p>
            <div class="submission-page__section-actions">
              <button
                type="button"
                class="btn btn--secondary btn--sm"
                @click="openTool('attacknavigator')"
              >
                Open ATT&amp;CK Navigator
              </button>
            </div>
            <datalist id="attack-tactics">
              <option
                v-for="tactic in attackCatalog.tactics"
                :key="tactic.id"
                :value="tactic.name"
              />
            </datalist>
            <datalist id="attack-techniques">
              <option
                v-for="technique in attackCatalog.techniques"
                :key="technique.id"
                :value="technique.id"
              >
                {{ technique.id }} — {{ technique.name }}
              </option>
            </datalist>
            <p v-if="!form.attack_mapping.length" class="submission-page__empty">
              No ATT&amp;CK rows recorded yet.
            </p>
            <div
              v-for="(row, index) in form.attack_mapping"
              :key="`mapping-${index}`"
              class="submission-page__row submission-page__row--mapping"
            >
              <label class="submission-page__field">
                <span class="form-label">Tactic</span>
                <input
                  v-model="row.tactic"
                  class="form-input"
                  type="text"
                  list="attack-tactics"
                  placeholder="Execution"
                  data-field="mapping-tactic"
                />
              </label>
              <label class="submission-page__field">
                <span class="form-label">Technique</span>
                <input
                  v-model="row.technique"
                  class="form-input"
                  type="text"
                  list="attack-techniques"
                  placeholder="T1059.001"
                  data-field="mapping-technique"
                />
                <small
                  v-if="techniqueStatus(row)"
                  class="form-hint"
                  :class="{
                    'form-hint--ok': techniqueStatus(row).ok,
                    'form-hint--error': !techniqueStatus(row).ok,
                  }"
                >
                  {{ techniqueStatus(row).text }}
                </small>
              </label>
              <label class="submission-page__field">
                <span class="form-label">Objective</span>
                <input
                  v-model="row.objective"
                  class="form-input"
                  type="text"
                  placeholder="What the adversary was trying to achieve"
                  data-field="mapping-objective"
                />
              </label>
              <label class="submission-page__field">
                <span class="form-label">Impact</span>
                <input
                  v-model="row.impact"
                  class="form-input"
                  type="text"
                  placeholder="What it meant for this environment"
                  data-field="mapping-impact"
                />
              </label>
              <button
                type="button"
                class="btn btn--danger btn--sm submission-page__remove"
                @click="removeRow('attack_mapping', index)"
              >
                Remove
              </button>
            </div>
            <button type="button" class="btn btn--secondary btn--sm" @click="addRow('attack_mapping')">
              Add ATT&amp;CK row
            </button>
          </section>
        </fieldset>

        <div v-if="canEdit" class="submission-page__actions">
          <button type="submit" class="btn btn--secondary" :disabled="busy">
            {{ saving ? 'Saving...' : 'Save draft' }}
          </button>
          <button
            type="button"
            class="btn btn--primary"
            :disabled="busy"
            @click="submitForGrading"
          >
            {{ submitting ? 'Submitting...' : 'Submit for grading' }}
          </button>
        </div>
      </form>
    </template>
  </main>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from '../api/axios'
import { useToolPanel } from '../composables/useToolPanel'

const TIMELINE_FIELDS = ['time', 'event', 'evidence']
const FINDING_FIELDS = ['finding', 'severity', 'evidence']
const MAPPING_FIELDS = ['tactic', 'technique', 'objective', 'impact']

const route = useRoute()
const router = useRouter()
const labId = computed(() => Number(route.params.labId || 0))

function goBack() {
  // The notebook opens from the exercise workspace, so history is the exact
  // place to return to. A direct link has no workspace behind it; fall back to
  // the exercise catalogue rather than leaving the platform.
  if (typeof window !== 'undefined' && window.history.length > 1) {
    router.back()
  } else {
    router.push('/exercises')
  }
}

function onKeydown(event) {
  if (event.key === 'Escape') goBack()
}

const state = ref('loading')
const error = ref('')
const message = ref('')
const saving = ref(false)
const submitting = ref(false)
const submission = ref(null)
const requirements = ref({
  required_sections: [],
  notebook_required: false,
  report_questions: [],
  assessment_criteria: [],
})

function blankNotebook() {
  return {
    finding: '',
    evidence: '',
    alternative_explanation: '',
    recommended_response: '',
  }
}

function blankRow(fields) {
  return Object.fromEntries(fields.map((field) => [field, '']))
}

const form = reactive({
  verdict: '',
  confidence: '',
  notebook: blankNotebook(),
  timeline: [],
  findings: [],
  detection_text: '',
  attack_mapping: [],
})

const status = computed(() => submission.value?.status || 'draft')
const canEdit = computed(() => status.value !== 'graded')
const busy = computed(() => saving.value || submitting.value)
const flagOnly = computed(
  () =>
    requirements.value.required_sections.length === 0
    && !requirements.value.notebook_required
)
const statusLabel = computed(() => {
  if (!submission.value) return 'New draft'
  return status.value.charAt(0).toUpperCase() + status.value.slice(1)
})

const { openTool } = useToolPanel()
const attackCatalog = ref({ tactics: [], techniques: [] })
const attackById = computed(
  () =>
    new Map(
      attackCatalog.value.techniques.map((item) => [
        String(item.id).toUpperCase(),
        item,
      ]),
    ),
)

function techniqueStatus(row) {
  const raw = String(row?.technique || '').trim()
  if (!raw) return null
  const entry = attackById.value.get(raw.toUpperCase())
  if (!entry) {
    return {
      ok: false,
      text: 'Unknown technique ID. Search the ATT&CK Navigator, then use the T-number.',
    }
  }
  const tactics = entry.tactics.length ? ` — ${entry.tactics.join(', ')}` : ''
  return { ok: true, text: `${entry.name}${tactics}` }
}

function setNow(row) {
  const now = new Date()
  const date = now.toISOString().slice(0, 10)
  const time = now.toTimeString().slice(0, 8)
  row.time = `${date} ${time}`
}

function apiDetail(err, fallback) {
  const detail = err?.response?.data?.detail
  return typeof detail === 'string' && detail ? detail : fallback
}

function isRequired(section) {
  return requirements.value.required_sections.includes(section)
}

function normalizeRows(value, fields) {
  const rows = Array.isArray(value) ? value : []
  return rows.map((row) => {
    const normalized = {}
    for (const field of fields) normalized[field] = String(row?.[field] ?? '')
    return normalized
  })
}

function applySubmission(data) {
  submission.value = data
  form.verdict = data.verdict || ''
  form.confidence = data.confidence || ''
  if (data.notebook && typeof data.notebook === 'object' && !Array.isArray(data.notebook)) {
    form.notebook = { ...blankNotebook(), ...data.notebook }
  } else if (typeof data.notebook === 'string') {
    // Legacy rows may hold a plain string instead of the structured object.
    form.notebook = { ...blankNotebook(), finding: data.notebook }
  } else {
    form.notebook = blankNotebook()
  }
  form.timeline = normalizeRows(data.timeline, TIMELINE_FIELDS)
  form.findings = normalizeRows(data.findings, FINDING_FIELDS)
  form.detection_text = data.detection_text || ''
  form.attack_mapping = normalizeRows(data.attack_mapping, MAPPING_FIELDS)
}

function resetForm() {
  form.verdict = ''
  form.confidence = ''
  form.notebook = blankNotebook()
  form.timeline = []
  form.findings = []
  form.detection_text = ''
  form.attack_mapping = []
}

function addRow(target) {
  if (target === 'timeline') form.timeline.push(blankRow(TIMELINE_FIELDS))
  else if (target === 'findings') form.findings.push(blankRow(FINDING_FIELDS))
  else if (target === 'attack_mapping') form.attack_mapping.push(blankRow(MAPPING_FIELDS))
}

function removeRow(target, index) {
  form[target].splice(index, 1)
}

function cleanRows(rows, fields) {
  return rows
    .filter((row) => fields.some((field) => String(row[field] || '').trim()))
    .map((row) => Object.fromEntries(fields.map((field) => [field, String(row[field] || '').trim()])))
}

function notebookPayload() {
  const filled = Object.values(form.notebook).some((value) => String(value || '').trim())
  if (!filled) return null
  return Object.fromEntries(
    Object.entries(form.notebook).map(([key, value]) => [key, String(value || '').trim()])
  )
}

function buildPayload() {
  return {
    verdict: form.verdict.trim() || null,
    confidence: form.confidence || null,
    notebook: notebookPayload(),
    timeline: cleanRows(form.timeline, TIMELINE_FIELDS),
    findings: cleanRows(form.findings, FINDING_FIELDS),
    detection_text: form.detection_text.trim() || null,
    attack_mapping: cleanRows(form.attack_mapping, MAPPING_FIELDS),
  }
}

async function load() {
  state.value = 'loading'
  error.value = ''
  if (!Number.isInteger(labId.value) || labId.value <= 0) {
    state.value = 'error'
    error.value = 'This exercise link is missing a lab id.'
    return
  }

  try {
    const { data } = await axios.get('/labs/attack-catalog')
    attackCatalog.value = {
      tactics: Array.isArray(data?.tactics) ? data.tactics : [],
      techniques: Array.isArray(data?.techniques) ? data.techniques : [],
    }
  } catch {
    // Validation still runs on the server; the form works without the datalists.
  }

  try {
    const { data } = await axios.get(`/labs/${labId.value}/submission/requirements`)
    requirements.value = {
      required_sections: Array.isArray(data?.required_sections) ? data.required_sections : [],
      notebook_required: Boolean(data?.notebook_required),
      report_questions: Array.isArray(data?.report_questions) ? data.report_questions : [],
      assessment_criteria: Array.isArray(data?.assessment_criteria)
        ? data.assessment_criteria
        : [],
    }
  } catch (err) {
    state.value = 'error'
    error.value = apiDetail(err, 'Could not load this exercise.')
    return
  }

  try {
    const { data } = await axios.get(`/labs/${labId.value}/submission`)
    applySubmission(data)
  } catch (err) {
    if (err?.response?.status === 404) {
      // No row yet: the first save creates the draft.
      resetForm()
      submission.value = null
    } else {
      state.value = 'error'
      error.value = apiDetail(err, 'Could not load your submission.')
      return
    }
  }

  state.value = 'ready'
}

async function saveDraft() {
  if (!canEdit.value || busy.value) return
  saving.value = true
  error.value = ''
  message.value = ''
  try {
    const { data } = await axios.put(`/labs/${labId.value}/submission`, buildPayload())
    applySubmission(data)
    message.value = 'Draft saved.'
  } catch (err) {
    error.value = apiDetail(err, 'Could not save the draft.')
  } finally {
    saving.value = false
  }
}

async function submitForGrading() {
  if (!canEdit.value || busy.value) return
  submitting.value = true
  error.value = ''
  message.value = ''
  try {
    // /submit grades the stored row. Persist the current form first so a
    // learner who filled the notebook and pressed Submit (without Save draft)
    // does not get "No submission found".
    const saved = await axios.put(`/labs/${labId.value}/submission`, buildPayload())
    applySubmission(saved.data)
    const { data } = await axios.post(`/labs/${labId.value}/submission/submit`)
    applySubmission(data)
    message.value = 'Submitted for grading.'
  } catch (err) {
    error.value = apiDetail(err, 'Could not submit the exercise.')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  load()
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.submission-page {
  width: min(100%, 62rem);
  margin: 0 auto;
  padding: 1.5rem;
  display: grid;
  gap: 1rem;
}

.submission-page__head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 1rem;
  align-items: start;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border-color);
}

.submission-page__eyebrow {
  margin: 0 0 0.25rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
}

.submission-page__head h1 {
  margin: 0 0 0.35rem;
}

.submission-page__intro {
  margin: 0;
  max-width: 40rem;
  color: var(--text-muted);
}

.submission-page__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5rem;
}

.submission-page__status {
  display: inline-block;
  padding: 0.15rem 0.55rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: capitalize;
  background: #e2e8f0;
  color: #334155;
}

.submission-page__status--submitted {
  background: #fef3c7;
  color: #92400e;
}

.submission-page__status--graded {
  background: #dcfce7;
  color: #166534;
}

.submission-page__attempt {
  color: var(--text-muted);
  font-size: 0.8rem;
}

.submission-page__notice,
.submission-page__message {
  margin: 0;
  padding: 0.6rem 0.8rem;
  border-radius: 0.5rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
}

.submission-page__message {
  color: #166534;
  background: #dcfce7;
  border-color: #bbf7d0;
}

.submission-page__grade {
  display: grid;
  gap: 0.35rem;
  padding: 0.9rem 1rem;
  border-radius: 0.6rem;
  background: #dcfce7;
  color: #166534;
}

.submission-page__grade p {
  margin: 0;
}

.submission-page__grade strong {
  font-size: 1.35rem;
}

.submission-page__note {
  color: #166534;
  font-size: 0.82rem;
}

.submission-page__form {
  display: grid;
  gap: 1rem;
}

.submission-page__fieldset {
  display: grid;
  gap: 1rem;
  margin: 0;
  padding: 0;
  border: 0;
  min-width: 0;
}

.submission-page__fieldset:disabled {
  opacity: 0.75;
}

.submission-page__section {
  display: grid;
  gap: 0.75rem;
  padding: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 0.8rem;
  background: var(--bg-secondary);
}

.submission-page__section h2 {
  margin: 0;
  font-size: 1rem;
}

.submission-page__section-head {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  align-items: center;
}

.submission-page__required {
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  background: var(--accent-bg);
  color: var(--accent);
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.submission-page__questions {
  margin: 0;
  padding-left: 1.2rem;
  color: var(--text-secondary);
  display: grid;
  gap: 0.3rem;
  font-size: 0.88rem;
}

.submission-page__grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

.submission-page__field {
  display: grid;
  gap: 0.3rem;
}

.submission-page__field--wide {
  grid-column: 1 / -1;
}

.form-hint {
  display: block;
  margin-top: 0.25rem;
  color: var(--text-secondary);
  font-size: 0.76rem;
  line-height: 1.4;
}

.form-hint--ok {
  color: #4ade80;
}

.form-hint--error {
  color: #fca5a5;
}

.submission-page__time {
  display: flex;
  gap: 0.4rem;
  align-items: center;
}

.submission-page__time .form-input {
  flex: 1 1 auto;
}

.submission-page__section-actions {
  display: flex;
  gap: 0.5rem;
  margin: 0.5rem 0;
}

.submission-page__row {
  display: grid;
  grid-template-columns: 1fr 1.4fr 1.4fr auto;
  gap: 0.6rem;
  align-items: end;
  padding: 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 0.55rem;
}

.submission-page__row--mapping {
  grid-template-columns: repeat(4, 1fr) auto;
}

.submission-page__remove {
  align-self: end;
}

.submission-page__code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.8rem;
}

.submission-page__empty {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.88rem;
}

.submission-page__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
  justify-content: flex-end;
}

@media (max-width: 760px) {
  .submission-page {
    padding: 0.9rem;
  }

  .submission-page__grid,
  .submission-page__row,
  .submission-page__row--mapping {
    grid-template-columns: 1fr;
  }

  .submission-page__actions,
  .submission-page__actions .btn {
    width: 100%;
  }
}
</style>
