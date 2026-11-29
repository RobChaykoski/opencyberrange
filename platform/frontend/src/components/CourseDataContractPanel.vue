<template>
  <section class="contract" aria-labelledby="contract-title">
    <div class="contract__head">
      <div>
        <p class="contract__eyebrow">Data and privacy</p>
        <h2 id="contract-title">Course data contract</h2>
        <p class="contract__lede">
          This course decides what it can support. You decide what you agree to.
          Nothing optional happens by default, and the course must tell you what a
          mode costs before you choose it.
        </p>
      </div>
    </div>

    <p v-if="error" class="form-error" role="alert">{{ error }}</p>
    <p v-if="message" class="contract__message" role="status">{{ message }}</p>
    <p v-if="loading" class="contract__empty">Loading the data contract...</p>

    <template v-else-if="!contract">
      <p class="contract__empty">
        This course has not published a data contract yet.
        <template v-if="isInstructor">
          Learners cannot consent until one is published.
        </template>
      </p>
      <form v-if="isInstructor" class="contract__form" @submit.prevent="publish">
        <h3>Publish a contract</h3>
        <label class="contract__field">
          <span>Version</span>
          <input v-model.trim="draft.version" type="text" maxlength="16" placeholder="1.0" required />
        </label>
        <fieldset class="contract__fieldset">
          <legend>Supported modes</legend>
          <label v-for="option in MODE_ORDER" :key="option" class="contract__check">
            <input
              type="checkbox"
              :value="option"
              :checked="draft.supported.includes(option)"
              @change="toggleSupported(option)"
            />
            <span><strong>{{ MODES[option].label }}</strong> — {{ MODES[option].detail }}</span>
          </label>
        </fieldset>
        <label class="contract__field">
          <span>Default mode</span>
          <select v-model="draft.defaultMode">
            <option v-for="option in draft.supported" :key="option" :value="option">
              {{ option }} — {{ MODES[option].label }}
            </option>
          </select>
        </label>
        <fieldset class="contract__fieldset">
          <legend>Optional processing the course may offer</legend>
          <label v-for="(label, purpose) in PURPOSE_LABELS" :key="purpose" class="contract__check">
            <input
              type="checkbox"
              :value="purpose"
              :checked="draft.optional.includes(purpose)"
              @change="toggleOptional(purpose)"
            />
            <span>{{ label }}</span>
          </label>
        </fieldset>
        <label
          v-for="option in unsupportedDraftModes"
          :key="option"
          class="contract__field"
        >
          <span>What learners lose without mode {{ option }}</span>
          <textarea v-model.trim="draft.consequences[option]" rows="2"></textarea>
        </label>
        <button type="submit" class="btn btn--primary" :disabled="busy">
          {{ busy ? 'Publishing...' : 'Publish contract' }}
        </button>
      </form>
    </template>

    <template v-else>
      <div class="contract__summary">
        <div>
          <h3>Version {{ contract.version }}</h3>
          <p class="contract__meta">
            Published {{ formatDate(contract.published_at) }} · default mode
            {{ contract.default_mode }}
          </p>
        </div>
        <ul class="contract__purposes">
          <li v-for="purpose in contract.required_processing" :key="`req-${purpose}`">
            <span class="contract__tag contract__tag--required">Required</span>
            {{ purposeLabel(purpose) }}
          </li>
          <li v-for="purpose in contract.optional_processing" :key="`opt-${purpose}`">
            <span class="contract__tag">Optional</span>
            {{ purposeLabel(purpose) }}
          </li>
        </ul>
      </div>

      <div v-if="!isInstructor" class="contract__choice">
        <fieldset class="contract__fieldset">
          <legend>How your work may be used</legend>
          <label v-for="option in MODE_ORDER" :key="option" class="contract__mode">
            <input
              v-model="mode"
              type="radio"
              name="data-mode"
              :value="option"
              :disabled="!isSupported(option)"
            />
            <span class="contract__mode-body">
              <strong>{{ option }} — {{ MODES[option].label }}</strong>
              <span class="contract__mode-detail">{{ MODES[option].detail }}</span>
              <span v-if="!isSupported(option)" class="contract__consequence">
                Not supported by this course.
                {{ contract.unsupported_consequences[option] || 'Ask your instructor what this means for you.' }}
              </span>
            </span>
          </label>
        </fieldset>

        <fieldset v-if="optionalPurposes.length" class="contract__fieldset">
          <legend>Optional processing</legend>
          <label v-for="purpose in optionalPurposes" :key="purpose" class="contract__check">
            <input v-model="purposes[purpose]" type="checkbox" />
            <span>{{ purposeLabel(purpose) }}</span>
          </label>
        </fieldset>

        <p v-if="consent" class="contract__current">
          You consented to version {{ consent.contract_version }} in mode
          {{ consent.mode }} on {{ formatDate(consent.granted_at) }}.
          <span v-if="staleConsent">
            The course has published version {{ contract.version }} since then.
          </span>
        </p>

        <div class="contract__actions">
          <button type="button" class="btn btn--primary" :disabled="busy" @click="saveConsent">
            {{ consent && !staleConsent ? 'Update consent' : 'Record consent' }}
          </button>
          <button
            v-if="consent && !confirmingWithdraw"
            type="button"
            class="btn btn--secondary"
            :disabled="busy"
            @click="confirmingWithdraw = true"
          >
            Withdraw consent
          </button>
          <div v-if="consent && confirmingWithdraw" class="contract__confirm" role="group" aria-label="Confirm withdrawal">
            <p>
              Withdrawing stops optional processing. Your existing evidence
              stays, but future exports that need your consent will be refused
              until you consent again.
            </p>
            <div class="contract__actions">
              <button type="button" class="btn btn--danger btn--sm" :disabled="busy" @click="withdrawConsent">
                Yes, withdraw
              </button>
              <button type="button" class="btn btn--secondary btn--sm" :disabled="busy" @click="confirmingWithdraw = false">
                Keep consent
              </button>
            </div>
          </div>
        </div>
      </div>

      <form v-else class="contract__form" @submit.prevent="publish">
        <h3>Publish a new version</h3>
        <p class="contract__meta">
          A new version asks every learner to review and consent again. Recording
          consent against an older version is refused.
        </p>
        <label class="contract__field">
          <span>Version</span>
          <input v-model.trim="draft.version" type="text" maxlength="16" placeholder="1.1" required />
        </label>
        <fieldset class="contract__fieldset">
          <legend>Supported modes</legend>
          <label v-for="option in MODE_ORDER" :key="option" class="contract__check">
            <input
              type="checkbox"
              :value="option"
              :checked="draft.supported.includes(option)"
              @change="toggleSupported(option)"
            />
            <span><strong>{{ MODES[option].label }}</strong> — {{ MODES[option].detail }}</span>
          </label>
        </fieldset>
        <label class="contract__field">
          <span>Default mode</span>
          <select v-model="draft.defaultMode">
            <option v-for="option in draft.supported" :key="option" :value="option">
              {{ option }} — {{ MODES[option].label }}
            </option>
          </select>
        </label>
        <fieldset class="contract__fieldset">
          <legend>Optional processing the course may offer</legend>
          <label v-for="(label, purpose) in PURPOSE_LABELS" :key="purpose" class="contract__check">
            <input
              type="checkbox"
              :value="purpose"
              :checked="draft.optional.includes(purpose)"
              @change="toggleOptional(purpose)"
            />
            <span>{{ label }}</span>
          </label>
        </fieldset>
        <label
          v-for="option in unsupportedDraftModes"
          :key="option"
          class="contract__field"
        >
          <span>What learners lose without mode {{ option }}</span>
          <textarea v-model.trim="draft.consequences[option]" rows="2"></textarea>
        </label>
        <button type="submit" class="btn btn--primary" :disabled="busy">
          {{ busy ? 'Publishing...' : 'Publish version' }}
        </button>
      </form>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import axios from '../api/axios'

const props = defineProps({
  courseId: { type: [String, Number], required: true },
  isInstructor: { type: Boolean, default: false },
})

const MODE_ORDER = ['A', 'B', 'C']
const MODES = {
  A: {
    label: 'Standard',
    detail:
      'The course team and platform process your evidence for grading, security, and course improvement.',
  },
  B: {
    label: 'Learner-controlled',
    detail:
      'You decide each optional use separately. Nothing optional happens unless you grant it.',
  },
  C: {
    label: 'Opt-out of optional processing',
    detail:
      'You decline optional processing. The course must tell you what that costs before you choose it.',
  },
}
const PURPOSE_LABELS = {
  grading: 'Grading',
  platform_security: 'Platform security',
  legal_obligation: 'Legal obligation',
  institutional_retention: 'Long-term institutional retention',
  portfolio_publication: 'Portfolio publication',
  organizational_memory: 'Organizational memory (de-identified aggregate)',
}

const contract = ref(null)
const consent = ref(null)
const loading = ref(true)
const busy = ref(false)
const confirmingWithdraw = ref(false)
const error = ref('')
const message = ref('')

const mode = ref('A')
const purposes = reactive({})

const draft = reactive({
  version: '',
  supported: ['A'],
  defaultMode: 'A',
  optional: [],
  consequences: {},
})

const optionalPurposes = computed(() => contract.value?.optional_processing ?? [])

const staleConsent = computed(
  () => consent.value && contract.value && consent.value.contract_version !== contract.value.version,
)

const unsupportedDraftModes = computed(() =>
  MODE_ORDER.filter((option) => !draft.supported.includes(option)),
)

function purposeLabel(purpose) {
  return PURPOSE_LABELS[purpose] || purpose.replaceAll('_', ' ')
}

function formatDate(value) {
  if (!value) return 'an earlier date'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString()
}

function isSupported(option) {
  return (contract.value?.supported_modes ?? []).includes(option)
}

function resetDraft() {
  if (!contract.value) {
    draft.version = ''
    draft.supported = ['A']
    draft.defaultMode = 'A'
    draft.optional = []
    draft.consequences = {}
    return
  }
  draft.version = ''
  draft.supported = [...contract.value.supported_modes]
  draft.defaultMode = contract.value.default_mode
  draft.optional = [...contract.value.optional_processing]
  draft.consequences = {}
  for (const option of MODE_ORDER) {
    draft.consequences[option] = contract.value.unsupported_consequences?.[option] || ''
  }
}

function toggleSupported(option) {
  if (draft.supported.includes(option)) {
    if (draft.supported.length === 1) return
    draft.supported = draft.supported.filter((item) => item !== option)
  } else {
    draft.supported = [...draft.supported, option].sort()
  }
  if (!draft.supported.includes(draft.defaultMode)) {
    draft.defaultMode = draft.supported[0]
  }
}

function toggleOptional(purpose) {
  draft.optional = draft.optional.includes(purpose)
    ? draft.optional.filter((item) => item !== purpose)
    : [...draft.optional, purpose]
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const contractResponse = await axios
      .get(`/courses/${props.courseId}/data-contract`)
      .catch((err) => {
        if (err.response?.status === 404) return null
        throw err
      })
    contract.value = contractResponse?.data ?? null

    const consentResponse = await axios
      .get(`/courses/${props.courseId}/consent`)
      .catch((err) => {
        if (err.response?.status === 404) return null
        throw err
      })
    consent.value = consentResponse?.data?.consent ?? null

    mode.value =
      consent.value?.mode || contract.value?.default_mode || contract.value?.supported_modes?.[0] || 'A'
    for (const purpose of Object.keys(purposes)) delete purposes[purpose]
    for (const purpose of optionalPurposes.value) {
      purposes[purpose] = consent.value?.purposes?.[purpose] === 'granted'
    }
    resetDraft()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not load the data contract.'
  } finally {
    loading.value = false
  }
}

async function saveConsent() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    const payload = {}
    for (const purpose of optionalPurposes.value) {
      payload[purpose] = purposes[purpose] ? 'granted' : 'declined'
    }
    await axios.put(`/courses/${props.courseId}/consent`, {
      contract_version: contract.value.version,
      mode: mode.value,
      purposes: payload,
    })
    message.value = `Consent recorded: mode ${mode.value} for version ${contract.value.version}.`
    await load()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not record your consent.'
  } finally {
    busy.value = false
  }
}

async function withdrawConsent() {
  busy.value = true
  confirmingWithdraw.value = false
  error.value = ''
  message.value = ''
  try {
    await axios.post(`/courses/${props.courseId}/consent/withdraw`, {})
    message.value = 'Consent withdrawn. Only required processing continues.'
    await load()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not withdraw your consent.'
  } finally {
    busy.value = false
  }
}

async function publish() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    const consequences = {}
    for (const option of unsupportedDraftModes.value) {
      if (draft.consequences[option]) consequences[option] = draft.consequences[option]
    }
    await axios.post(`/courses/${props.courseId}/data-contract`, {
      version: draft.version,
      supported_modes: draft.supported,
      default_mode: draft.defaultMode,
      required_processing: contract.value?.required_processing ?? ['grading', 'platform_security'],
      optional_processing: draft.optional,
      unsupported_consequences: consequences,
    })
    message.value = `Version ${draft.version} published. Learners will be asked to review it.`
    await load()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not publish that contract.'
  } finally {
    busy.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.contract {
  display: grid;
  gap: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 0.9rem;
  background: var(--bg-secondary);
  padding: 1.1rem;
}

.contract__eyebrow {
  margin: 0 0 0.2rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent-text);
}

.contract__head h2 {
  margin: 0 0 0.35rem;
}

.contract__lede {
  margin: 0;
  max-width: 75ch;
  color: var(--text-secondary);
}

.contract__summary {
  display: grid;
  gap: 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 0.75rem;
  background: var(--bg-primary);
  padding: 0.85rem;
}

.contract__summary h3 {
  margin: 0;
}

.contract__meta {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.86rem;
}

.contract__purposes {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.3rem;
  font-size: 0.88rem;
}

.contract__tag {
  display: inline-block;
  margin-right: 0.35rem;
  padding: 0.08rem 0.4rem;
  border-radius: 999px;
  background: var(--bg-secondary);
  color: var(--text-muted);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.contract__tag--required {
  background: var(--accent-bg);
  color: var(--accent-text);
}

.contract__choice,
.contract__form {
  display: grid;
  gap: 0.8rem;
}

.contract__form h3 {
  margin: 0;
}

.contract__fieldset {
  margin: 0;
  padding: 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 0.6rem;
  display: grid;
  gap: 0.45rem;
}

.contract__fieldset legend {
  padding: 0 0.35rem;
  font-weight: 700;
  font-size: 0.86rem;
}

.contract__check,
.contract__mode {
  display: flex;
  gap: 0.55rem;
  align-items: flex-start;
  font-size: 0.9rem;
}

.contract__mode-body {
  display: grid;
  gap: 0.15rem;
}

.contract__mode-detail {
  color: var(--text-secondary);
  font-size: 0.84rem;
}

.contract__consequence {
  color: var(--danger, var(--text-secondary));
  font-size: 0.82rem;
}

.contract__field {
  display: grid;
  gap: 0.3rem;
  font-size: 0.9rem;
}

.contract__field input,
.contract__field select,
.contract__field textarea {
  padding: 0.45rem 0.55rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font: inherit;
}

.contract__confirm {
  display: grid;
  gap: 0.5rem;
  padding: 0.6rem 0.7rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--danger, #c0392b);
  border-radius: 8px;
  background: var(--bg-primary);
  font-size: 0.86rem;
}

.contract__confirm p {
  margin: 0;
  color: var(--text-secondary);
}

.contract__current {  margin: 0;
  padding: 0.55rem 0.7rem;
  border-left: 3px solid var(--accent);
  border-radius: 0 6px 6px 0;
  background: var(--bg-primary);
  color: var(--text-secondary);
  font-size: 0.86rem;
}

.contract__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.contract__message {
  color: var(--success);
  background: var(--success-bg);
  border: 1px solid var(--success);
  border-radius: 0.5rem;
  padding: 0.55rem 0.7rem;
}

.contract__empty {
  color: var(--text-secondary);
}
</style>
