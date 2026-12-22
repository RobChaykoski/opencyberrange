<template>
  <section class="external-credentials" aria-labelledby="external-credentials-title">
    <header class="external-credentials__head">
      <div>
        <p class="external-credentials__eyebrow">Further learning &amp; outside credentials</p>
        <h2 id="external-credentials-title">External learning mapped to your Career GPS</h2>
        <p class="external-credentials__intro">
          Record courses, certifications, or programs you completed outside OpenCyberRange.
          They are self-reported supporting signals: mapped to career families and
          competencies, shown separately from verified lab evidence, and never used as a
          hiring signal.
        </p>
      </div>
    </header>

    <p v-if="message" class="success-message" role="status">{{ message }}</p>
    <p v-if="error" class="error-message" role="alert">{{ error }}</p>

    <form class="external-form" @submit.prevent="submit">
      <div class="external-form__grid">
        <label class="external-field" for="external-opportunity">
          <span>Curated opportunity (optional)</span>
          <select id="external-opportunity" v-model="form.opportunity_id" class="form-input" @change="applyOpportunity">
            <option value="">Other / custom credential</option>
            <option v-for="op in opportunities" :key="op.id" :value="op.id">
              {{ op.title }} — {{ op.provider }}
            </option>
          </select>
        </label>
        <label class="external-field" for="external-subject">
          <span>Subject area</span>
          <select id="external-subject" v-model="form.subject" class="form-input" :required="!form.opportunity_id">
            <option value="">Choose a subject</option>
            <option v-for="subject in subjects" :key="subject.key" :value="subject.key">
              {{ subject.label }}
            </option>
          </select>
        </label>
        <label class="external-field" for="external-title">
          <span>Credential title</span>
          <input id="external-title" v-model="form.title" class="form-input" type="text" maxlength="160" required />
        </label>
        <label class="external-field" for="external-issuer">
          <span>Issuer</span>
          <input id="external-issuer" v-model="form.issuer" class="form-input" type="text" maxlength="160" required />
        </label>
        <label class="external-field" for="external-type">
          <span>Type</span>
          <select id="external-type" v-model="form.credential_type" class="form-input">
            <option v-for="type in credentialTypes" :key="type" :value="type">{{ type }}</option>
          </select>
        </label>
        <label class="external-field" for="external-earned">
          <span>Earned on (optional)</span>
          <input id="external-earned" v-model="form.earned_at" class="form-input" type="date" />
        </label>
        <label class="external-field" for="external-url">
          <span>Credential URL (optional)</span>
          <input id="external-url" v-model="form.credential_url" class="form-input" type="url" maxlength="500" placeholder="https://" />
        </label>
        <label class="external-field" for="external-id">
          <span>Credential ID (optional)</span>
          <input id="external-id" v-model="form.credential_id" class="form-input" type="text" maxlength="160" />
        </label>
      </div>
      <div class="external-form__actions">
        <button type="submit" class="btn btn--primary btn--sm" :disabled="saving">
          {{ saving ? 'Saving...' : editingId ? 'Update credential' : 'Add credential' }}
        </button>
        <button v-if="editingId" type="button" class="btn btn--secondary btn--sm" @click="resetForm">
          Cancel edit
        </button>
        <span class="external-form__note">Only you can see this record. Self-reported, not verified by the platform.</span>
      </div>
    </form>

    <div class="external-list">
      <h3>Your recorded credentials</h3>
      <p v-if="loading" class="external-empty">Loading...</p>
      <p v-else-if="!credentials.length" class="external-empty">
        No external credentials recorded yet. Add one when an outside course or certification
        matches a subject in your Career Atlas.
      </p>
      <ul v-else class="external-items">
        <li v-for="row in credentials" :key="row.id" class="external-item">
          <div class="external-item__body">
            <strong>{{ row.title }}</strong>
            <span class="external-item__issuer">{{ row.issuer }} · {{ row.credential_type }}</span>
            <span v-if="row.earned_at" class="external-item__meta">Earned {{ row.earned_at }}</span>
            <span class="external-item__tags">
              <span class="external-tag">Self-reported</span>
              <span v-if="row.subject_label" class="external-tag">{{ row.subject_label }}</span>
              <span v-for="family in row.career_family_keys" :key="family" class="external-tag">{{ family }}</span>
            </span>
            <a
              v-if="safeHttpUrl(row.credential_url)"
              :href="safeHttpUrl(row.credential_url)"
              target="_blank"
              rel="noopener noreferrer nofollow external"
              referrerpolicy="no-referrer"
              class="external-item__link"
            >
              View credential
            </a>
          </div>
          <div class="external-item__actions">
            <button type="button" class="btn btn--outline btn--xs" @click="edit(row)">Edit</button>
            <button
              v-if="confirmingId !== row.id"
              type="button"
              class="btn btn--ghost btn--xs"
              @click="confirmingId = row.id"
            >
              Delete
            </button>
            <button
              v-else
              type="button"
              class="btn btn--danger btn--xs"
              @click="remove(row)"
            >
              Confirm delete
            </button>
          </div>
        </li>
      </ul>
    </div>

    <div v-if="subjectsWithOpportunities.length" class="external-opportunities">
      <h3>Opportunities for further learning by subject</h3>
      <p class="external-opportunities__note">
        Curated external links. Verify cost, eligibility, and certificate terms with the provider.
        These are references, not OpenCyberRange assessments or copies of provider content.
      </p>
      <div v-for="subject in subjectsWithOpportunities" :key="subject.key" class="external-subject">
        <h4>{{ subject.label }}</h4>
        <p v-if="subject.summary" class="external-subject__summary">{{ subject.summary }}</p>
        <ul class="external-opportunity-list">
          <li v-for="op in subject.opportunities" :key="op.id" class="external-opportunity">
            <a
              v-if="safeHttpUrl(op.url)"
              :href="safeHttpUrl(op.url)"
              target="_blank"
              rel="noopener noreferrer nofollow external"
              referrerpolicy="no-referrer"
            >
              {{ op.title }}
            </a>
            <span class="external-opportunity__provider">{{ op.provider }}</span>
            <span class="external-opportunity__meta">
              {{ op.kind }} · {{ op.cost }}<template v-if="op.duration"> · {{ op.duration }}</template>
              <template v-if="op.credential"> · {{ op.credential }}</template>
            </span>
          </li>
        </ul>
      </div>
    </div>

    <details v-if="catalogue?.starter_lab_ideas?.length" class="external-starter">
      <summary>Starter-lab references for Beginning Cybersecurity</summary>
      <p class="external-opportunities__note">
        Proposed reference-only ideas for authoring new beginner labs. They are not yet authored
        exercises and do not affect progress.
      </p>
      <ul>
        <li v-for="idea in catalogue.starter_lab_ideas" :key="idea.id">
          <strong>{{ idea.title }}</strong>
          <span>{{ idea.outline }}</span>
        </li>
      </ul>
    </details>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import axios from '../api/axios'
import { safeHttpUrl } from '../utils/url'

const emit = defineEmits(['changed'])

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const message = ref('')
const credentials = ref([])
const catalogue = ref(null)
const credentialTypes = ref(['course', 'certification', 'program', 'practice', 'degree', 'training', 'other'])
const editingId = ref(null)
const confirmingId = ref(null)
const form = reactive({
  opportunity_id: '',
  subject: '',
  title: '',
  issuer: '',
  credential_type: 'course',
  earned_at: '',
  credential_url: '',
  credential_id: '',
})

const subjects = computed(() => catalogue.value?.subjects || [])
const opportunities = computed(() => catalogue.value?.opportunities || [])
const subjectsWithOpportunities = computed(() => {
  const ops = opportunities.value
  return subjects.value
    .map((subject) => ({
      ...subject,
      opportunities: ops.filter((op) => (op.subjects || []).includes(subject.key)),
    }))
    .filter((subject) => subject.opportunities.length)
})

function applyOpportunity() {
  const op = opportunities.value.find((item) => item.id === form.opportunity_id)
  if (!op) return
  form.title = op.title
  form.issuer = op.provider
  form.credential_type = credentialTypes.value.includes(op.credential_type) ? op.credential_type : 'course'
  form.subject = (op.subjects || [])[0] || ''
}

function resetForm() {
  editingId.value = null
  form.opportunity_id = ''
  form.subject = ''
  form.title = ''
  form.issuer = ''
  form.credential_type = 'course'
  form.earned_at = ''
  form.credential_url = ''
  form.credential_id = ''
}

function edit(row) {
  editingId.value = row.id
  confirmingId.value = null
  form.opportunity_id = row.opportunity_id || ''
  form.subject = row.subject || ''
  form.title = row.title || ''
  form.issuer = row.issuer || ''
  form.credential_type = row.credential_type || 'course'
  form.earned_at = row.earned_at || ''
  form.credential_url = row.credential_url || ''
  form.credential_id = row.credential_id || ''
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [credResponse, catResponse] = await Promise.all([
      axios.get('/profile/external-credentials'),
      axios.get('/profile/learning-opportunities'),
    ])
    credentials.value = credResponse.data.credentials || []
    credentialTypes.value = credResponse.data.credential_types || credentialTypes.value
    catalogue.value = catResponse.data
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not load external credentials.'
  } finally {
    loading.value = false
  }
}

async function submit() {
  saving.value = true
  error.value = ''
  message.value = ''
  try {
    const payload = {
      title: form.title,
      issuer: form.issuer,
      credential_type: form.credential_type,
      opportunity_id: form.opportunity_id || null,
      subject: form.subject || null,
      credential_id: form.credential_id || null,
      credential_url: form.credential_url || null,
      earned_at: form.earned_at || null,
    }
    if (editingId.value) {
      await axios.put(`/profile/external-credentials/${editingId.value}`, payload)
      message.value = 'External credential updated.'
    } else {
      await axios.post('/profile/external-credentials', payload)
      message.value = 'External credential added to your Career GPS.'
    }
    resetForm()
    await load()
    emit('changed')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not save the external credential.'
    if (Array.isArray(error.value)) error.value = error.value.map((item) => item.msg || item).join('; ')
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  error.value = ''
  message.value = ''
  try {
    await axios.delete(`/profile/external-credentials/${row.id}`)
    confirmingId.value = null
    if (editingId.value === row.id) resetForm()
    await load()
    emit('changed')
    message.value = 'External credential removed.'
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not remove the external credential.'
  }
}

onMounted(load)
</script>

<style scoped>
.external-credentials {
  margin-top: 1.5rem;
  padding: 1.25rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.external-credentials__eyebrow {
  margin: 0 0 0.25rem;
  color: var(--text-muted);
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.external-credentials__head h2 {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.15rem;
}

.external-credentials__intro,
.external-opportunities__note {
  margin: 0.35rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.external-form {
  margin-top: 1rem;
  padding: 0.9rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}

.external-form__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.65rem;
}

.external-field {
  display: grid;
  gap: 0.25rem;
  color: var(--text-secondary);
  font-size: 0.72rem;
}

.external-form__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.75rem;
}

.external-form__note,
.external-empty,
.external-item__meta,
.external-opportunity__meta {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.external-list,
.external-opportunities,
.external-starter {
  margin-top: 1.1rem;
}

.external-list h3,
.external-opportunities h3 {
  margin: 0 0 0.5rem;
  color: var(--text-primary);
  font-size: 0.95rem;
}

.external-items,
.external-opportunity-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.external-item {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.65rem 0;
  border-bottom: 1px solid var(--border-color);
}

.external-item__body {
  display: grid;
  gap: 0.15rem;
  min-width: 0;
}

.external-item__issuer {
  color: var(--text-secondary);
  font-size: 0.75rem;
}

.external-item__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  margin-top: 0.2rem;
}

.external-tag {
  padding: 0.1rem 0.35rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  color: var(--text-secondary);
  font-size: 0.62rem;
}

.external-item__link {
  color: var(--accent);
  font-size: 0.72rem;
  font-weight: 600;
}

.external-item__actions {
  display: flex;
  flex: 0 0 auto;
  align-items: flex-start;
  gap: 0.3rem;
}

.external-subject {
  margin-top: 0.75rem;
  padding-top: 0.6rem;
  border-top: 1px solid var(--border-color);
}

.external-subject h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.85rem;
}

.external-subject__summary {
  margin: 0.2rem 0 0.35rem;
  color: var(--text-secondary);
  font-size: 0.75rem;
}

.external-opportunity {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.3rem 0.5rem;
  padding: 0.25rem 0;
  font-size: 0.78rem;
}

.external-opportunity a {
  color: var(--accent);
  font-weight: 600;
}

.external-opportunity__provider {
  color: var(--text-secondary);
}

.external-starter summary {
  color: var(--accent);
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 600;
}

.external-starter ul {
  display: grid;
  gap: 0.4rem;
  margin: 0.5rem 0 0;
  padding-left: 1.1rem;
  color: var(--text-secondary);
  font-size: 0.75rem;
  line-height: 1.45;
}

.external-starter li span {
  display: block;
  color: var(--text-muted);
}

@media (max-width: 700px) {
  .external-item {
    flex-direction: column;
  }
}
</style>
