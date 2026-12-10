<template>
  <div class="panel-section">
    <button type="button" @click="expanded = !expanded" class="expand-btn">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
           class="expand-icon" :class="{ 'expand-icon--open': expanded }" aria-hidden="true">
        <polyline points="9 18 15 12 9 6"/>
      </svg>
      Import / Export Users
    </button>

    <transition name="slide">
      <div v-if="expanded" class="create-form">
        <p class="section-desc">
          Move accounts between SWOCTS Cyber Range installations. Passwords are
          carried as hashes, so imported users keep their existing password.
          MFA, trusted devices, VPN keys, sessions, and learning progress are
          not included. Treat the export file as sensitive.
        </p>

        <div class="user-transfer-grid">
          <div class="user-transfer-card">
            <h4 class="section-title">Export accounts</h4>
            <p class="cell-muted">
              Download a JSON file you can import on another installation.
            </p>
            <label class="checkbox-label">
              <input type="checkbox" v-model="includeAvatars">
              <span>Include profile avatars (larger file)</span>
            </label>
            <label class="filter-field">
              <span class="filter-field__label">Reason for export (required)</span>
              <input
                v-model="exportReason"
                class="form-input"
                maxlength="500"
                placeholder="e.g. migrating accounts to a new server"
              >
            </label>
            <button
              class="btn btn--secondary btn--sm"
              :disabled="exporting || exportReason.trim().length < 5"
              @click="exportUsers"
            >
              {{ exporting ? 'Preparing...' : 'Download users JSON' }}
            </button>
            <p class="cell-muted">
              The reason is written to the audit log with the export.
            </p>
          </div>

          <div class="user-transfer-card">
            <h4 class="section-title">Import accounts</h4>
            <p class="cell-muted">
              Select a file exported from this or another installation.
              Preview first to see what would change.
            </p>
            <input
              type="file"
              accept=".json,application/json"
              class="form-input"
              @change="onImportFile"
            >
            <p v-if="importFileName" class="cell-muted file-name">
              Selected: {{ importFileName }}
            </p>
            <label class="checkbox-label">
              <input type="checkbox" v-model="updateExisting">
              <span>Update existing usernames instead of skipping them</span>
            </label>
            <div class="form-actions">
              <button
                class="btn btn--secondary btn--sm"
                :disabled="!importFile || importBusy"
                @click="previewImport"
              >
                {{ importBusy && importDryRun ? 'Checking...' : 'Preview' }}
              </button>
              <button
                class="btn btn--success btn--sm"
                :disabled="!importFile || importBusy"
                @click="askImport"
              >
                {{ importBusy && !importDryRun ? 'Importing...' : 'Import' }}
              </button>
            </div>
            <div v-if="importResult" class="user-import-result">
              <strong>
                {{ importResult.dry_run ? 'Preview' : 'Import complete' }}:
              </strong>
              {{ importResult.created }} created,
              {{ importResult.updated }} updated,
              {{ importResult.skipped }} skipped,
              {{ importResult.errors }} error(s).
              <ul v-if="importResult.warnings && importResult.warnings.length">
                <li v-for="(warning, index) in importResult.warnings" :key="index">
                  {{ warning }}
                </li>
              </ul>
              <p v-if="importResult.warnings_truncated" class="cell-muted">
                More warnings were not shown.
              </p>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <ConfirmDialog
      :open="confirmOpen"
      title="Import these accounts?"
      :message="confirmMessage"
      confirm-label="Import accounts"
      cancel-label="Cancel"
      busy-label="Importing..."
      :busy="importBusy"
      @confirm="confirmImport"
      @cancel="confirmOpen = false"
    />
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import ConfirmDialog from './ConfirmDialog.vue'
import { showToast } from './Toast.vue'
import axios from '../api/axios'
import { downloadBlob, filenameFromDisposition } from '../utils/download'

const emit = defineEmits(['refresh'])

const expanded = ref(false)
const includeAvatars = ref(false)
const exportReason = ref('')
const exporting = ref(false)
const importFile = ref(null)
const importFileName = ref('')
const updateExisting = ref(false)
const importBusy = ref(false)
const importDryRun = ref(true)
const importResult = ref(null)
const confirmOpen = ref(false)

const confirmMessage = computed(() => {
  const mode = updateExisting.value
    ? 'Existing usernames will be updated with the imported values.'
    : 'Existing usernames will be skipped.'
  return `Import users from ${importFileName.value || 'the selected file'}?\n\n${mode}`
})

function parseApiError(error, fallback = 'An error occurred') {
  const detail = error.response?.data?.detail
  if (!detail) return fallback
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((err) => {
        const field = err.loc?.slice(-1)[0] || 'field'
        const label = field.replace(/_/g, ' ')
        return `${label.charAt(0).toUpperCase() + label.slice(1)}: ${err.msg}`
      })
      .join('. ')
  }
  return fallback
}

async function exportUsers() {
  const reason = exportReason.value.trim()
  if (reason.length < 5) {
    showToast('Enter a reason of at least 5 characters before exporting.', 'error')
    return
  }
  exporting.value = true
  try {
    const response = await axios.get('/admin/users/export', {
      params: { include_avatars: includeAvatars.value, reason },
      responseType: 'blob',
    })
    const filename = filenameFromDisposition(
      response.headers?.['content-disposition'],
      'swocts-cyber-range-users.json'
    )
    downloadBlob(new Blob([response.data], { type: 'application/json' }), filename)
    exportReason.value = ''
    showToast('User export downloaded. Treat the file as sensitive.')
  } catch (error) {
    showToast(parseApiError(error, 'Failed to export users'), 'error')
  } finally {
    exporting.value = false
  }
}

function onImportFile(event) {
  const file = event.target?.files?.[0] || null
  importFile.value = file
  importFileName.value = file?.name || ''
  importResult.value = null
}

async function submitImport(dryRun) {
  if (!importFile.value) return
  importBusy.value = true
  importDryRun.value = dryRun
  importResult.value = null
  try {
    let payload
    try {
      payload = JSON.parse(await importFile.value.text())
    } catch {
      showToast('That file is not valid JSON.', 'error')
      return
    }
    const { data } = await axios.post('/admin/users/import', {
      payload,
      update: updateExisting.value,
      dry_run: dryRun,
    })
    importResult.value = data
    if (dryRun) {
      showToast(
        `Preview: ${data.created} would be created, ${data.updated} updated, ` +
        `${data.skipped} skipped, ${data.errors} error(s).`
      )
    } else {
      showToast(
        `Import complete: ${data.created} created, ${data.updated} updated, ` +
        `${data.skipped} skipped, ${data.errors} error(s).`
      )
      emit('refresh')
    }
  } catch (error) {
    showToast(parseApiError(error, 'User import failed'), 'error')
  } finally {
    importBusy.value = false
  }
}

const previewImport = () => submitImport(true)

function askImport() {
  if (!importFile.value) return
  confirmOpen.value = true
}

async function confirmImport() {
  confirmOpen.value = false
  await submitImport(false)
}
</script>

<style scoped>
.panel-section {
  margin-bottom: 1.5rem;
}
.expand-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: transparent;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 600;
  padding: 0;
}
.expand-icon {
  width: 16px;
  height: 16px;
  transition: transform 0.2s ease;
}
.expand-icon--open {
  transform: rotate(90deg);
}
.create-form {
  margin-top: 0.75rem;
  background: var(--bg-tertiary);
  border-radius: 8px;
  padding: 1rem;
}
.section-desc {
  margin: 0 0 0.85rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
  line-height: 1.55;
}
.user-transfer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  align-items: start;
}
.user-transfer-card {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  padding: 0.9rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
}
.section-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-secondary);
}
.cell-muted {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.8125rem;
  line-height: 1.5;
}
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
  cursor: pointer;
}
.filter-field {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}
.filter-field__label {
  color: var(--text-secondary);
  font-size: 0.8125rem;
  font-weight: 500;
}
.file-name {
  overflow-wrap: anywhere;
}
.form-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.user-import-result {
  margin-top: 0.35rem;
  padding: 0.6rem 0.75rem;
  border-radius: 6px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 0.8125rem;
  line-height: 1.5;
}
.slide-enter-active,
.slide-leave-active {
  transition: opacity 0.2s ease;
}
.slide-enter-from,
.slide-leave-to {
  opacity: 0;
}
</style>

