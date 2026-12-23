<template>
<div class="panel-header">
  <h3 class="section-title">Database Snapshots</h3>
  <button @click="createBackup" :disabled="creatingBackup" class="btn btn--success btn--sm">
    {{ creatingBackup ? 'Creating...' : 'Create Snapshot' }}
  </button>
</div>
<p class="section-desc">Snapshots capture all users, courses, enrollments, exercise assignments, scores, achievements, and activity logs. Use restore to roll back to a previous point in time.</p>

<!-- Restore from another system -->
<div class="panel-section">
  <button @click="showRestoreUpload = !showRestoreUpload" class="expand-btn">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
         class="expand-icon" :class="{ 'expand-icon--open': showRestoreUpload }">
      <polyline points="9 18 15 12 9 6"/>
    </svg>
    Restore from another system
  </button>

  <transition name="slide">
    <div v-if="showRestoreUpload" class="create-form">
      <p class="section-desc">
        Upload a plain SQL snapshot (<code>.sql</code>) created by another
        SWOCTS Cyber Range installation. A full restore replaces every account,
        course, and record in this installation — including the administrator
        account you are signed in with — so take a snapshot here first. To
        merge users without replacing the existing administrators, use
        <strong>Users → Import / Export Users</strong> instead.
      </p>
      <input
        type="file"
        accept=".sql,application/sql"
        class="form-input"
        @change="onRestoreUploadFile"
      >
      <p v-if="restoreUploadFileName" class="cell-muted file-name">
        Selected: {{ restoreUploadFileName }}
      </p>
      <label class="checkbox-label">
        <input type="checkbox" v-model="restoreUploadImmediately">
        <span>Restore immediately after upload</span>
      </label>
      <div class="form-actions">
        <button
          class="btn btn--warning"
          :disabled="!restoreUploadFile || restoreUploadBusy"
          @click="uploadRestoreBackup"
        >
          {{ restoreUploadBusy
            ? 'Working...'
            : (restoreUploadImmediately ? 'Upload and restore' : 'Upload snapshot') }}
        </button>
      </div>
      <p v-if="restoreUploadMessage" class="cell-muted">{{ restoreUploadMessage }}</p>
    </div>
  </transition>
</div>

<!-- Backup Activity Heatmap -->
<div class="backup-heatmap-card">
  <div class="backup-heatmap-header">
    <span class="backup-heatmap-title">{{ backupHeatmapData.totalBackups }} snapshot{{ backupHeatmapData.totalBackups === 1 ? '' : 's' }} in the last year</span>
    <div class="backup-heatmap-legend">
      <span class="heatmap-swatch heatmap-swatch--green"></span>
      <span class="cell-muted" style="margin-right:8px;">Backed up</span>
      <span class="heatmap-swatch heatmap-swatch--split"></span>
      <span class="cell-muted" style="margin-right:8px;">Changes after backup</span>
      <span class="heatmap-swatch heatmap-swatch--yellow"></span>
      <span class="cell-muted">Unbacked changes</span>
    </div>
  </div>
  <div class="backup-heatmap-scroll">
    <div class="backup-heatmap-grid">
      <div class="heatmap-day-labels">
        <span></span>
        <span>Mon</span>
        <span></span>
        <span>Wed</span>
        <span></span>
        <span>Fri</span>
        <span></span>
      </div>
      <div class="heatmap-columns">
        <div class="heatmap-month-labels">
          <span v-for="m in backupHeatmapData.monthLabels" :key="m.key" :style="{ gridColumn: m.col + ' / span ' + m.span }">{{ m.label }}</span>
        </div>
        <div class="heatmap-cells">
          <div v-for="(week, wi) in backupHeatmapData.weeks" :key="wi" class="heatmap-week">
            <template v-for="(day, di) in week" :key="di">
              <span v-if="day === null" class="heatmap-cell heatmap-cell--empty"></span>
              <span v-else class="heatmap-cell" :class="`heatmap-cell--${day.color}`" :title="day.tooltip"></span>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<div v-if="restoringBackup" class="restore-overlay">
  <div class="restore-overlay-content">
    <div class="spinner"></div>
    <p>Restoring database from snapshot...</p>
    <p class="cell-muted">Do not close this page.</p>
  </div>
</div>

<EmptyState v-if="backupsLoading">Loading snapshots...</EmptyState>
<EmptyState v-else-if="backups.length === 0">No snapshots available. Click "Create Snapshot" to create your first backup.</EmptyState>
<div v-else class="table-container">
  <table class="data-table data-table--compact">
    <thead>
      <tr>
        <th scope="col">Filename</th>
        <th scope="col">Size</th>
        <th scope="col">Created</th>
        <th style="text-align:right;">Actions</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="backup in backups" :key="backup.filename">
        <td class="cell-mono">{{ backup.filename }}</td>
        <td>{{ formatBackupSize(backup.size_bytes) }}</td>
        <td class="cell-muted">{{ formatDate(backup.created) }}</td>
        <td style="text-align:right;">
          <div class="backup-actions">
            <button @click="downloadBackup(backup.filename)" class="btn btn--secondary btn--xs" title="Download">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                <polyline points="7 10 12 15 17 10"/>
                <line x1="12" y1="15" x2="12" y2="3"/>
              </svg>
              Download
            </button>
            <button @click="confirmRestore(backup)" class="btn btn--warning btn--xs" :disabled="restoringBackup" title="Restore">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                <polyline points="1 4 1 10 7 10"/>
                <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
              </svg>
              Restore
            </button>
            <button @click="confirmDeleteBackup(backup)" class="btn btn--danger btn--xs" :disabled="deletingBackup === backup.filename" title="Delete">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                <polyline points="3 6 5 6 21 6"/>
                <path d="M19 6l-2 14H7L5 6"/>
                <path d="M10 11v6M14 11v6M9 6V4h6v2"/>
              </svg>
              {{ deletingBackup === backup.filename ? 'Deleting...' : 'Delete' }}
            </button>
          </div>
        </td>
      </tr>
    </tbody>
  </table>
</div>
</template>

<script setup>
// System → Backups. Owns the snapshot list, the actions on it (create,
// download, restore, delete), the upload-restore form, and the year heatmap.
// The destructive paths are unchanged: the same confirmation text, the same
// endpoints, the same refetch after success. Actions that clear a health
// warning report back through refresh-health so the shell can update the
// header dot and the health panel.
import { computed, onMounted, ref } from 'vue'

import api from '../api/axios'
import { parseApiError } from '../utils/apiErrors'
import { downloadBlob } from '../utils/download'
import { formatDate } from '../utils/timezone'
import { useConfirm } from '../composables/useConfirm'

import EmptyState from './ui/EmptyState.vue'

const emit = defineEmits(['notify', 'refresh-health'])
const { confirm: askConfirm, prompt: askPrompt } = useConfirm()

const backups = ref([])
const backupsLoading = ref(false)
const creatingBackup = ref(false)
const restoringBackup = ref(false)
const calendarDays = ref({})
const deletingBackup = ref(null)
const showRestoreUpload = ref(false)
const restoreUploadFile = ref(null)
const restoreUploadFileName = ref('')
const restoreUploadImmediately = ref(true)
const restoreUploadBusy = ref(false)
const restoreUploadMessage = ref('')

const fetchBackups = async () => {
  backupsLoading.value = true
  try {
    const { data } = await api.get('/admin/system/backups')
    backups.value = data.backups
  } catch {
    emit('notify', 'Failed to load backups', 'error')
  } finally {
    backupsLoading.value = false
  }
}

const fetchActivityCalendar = async () => {
  try {
    const { data } = await api.get('/admin/system/activity-calendar')
    calendarDays.value = data.days || {}
  } catch { /* silent */ }
}

const createBackup = async () => {
  creatingBackup.value = true
  try {
    const { data } = await api.post('/admin/system/backup')
    emit('notify', data.message)
    fetchBackups()
    fetchActivityCalendar()
    // A fresh backup clears the "last backup was N days ago" warning, so the
    // header dot and the health view should re-read now rather than wait for
    // their next poll.
    emit('refresh-health')
  } catch (e) {
    emit('notify', e.response?.data?.detail || 'Backup failed', 'error')
  } finally {
    creatingBackup.value = false
  }
}

const downloadBackup = async (filename) => {
  const entered = await askPrompt({
    title: 'Download backup',
    message: 'Why is this backup being downloaded? The reason is recorded in the audit log.',
    textLabel: 'Reason for download (minimum 5 characters)',
    placeholder: 'Explain why this backup is needed',
    confirmLabel: 'Download',
    minLength: 5,
  })
  const reason = (entered || '').trim()
  if (reason.length < 5) {
    if (entered !== null) {
      emit('notify', 'A reason of at least 5 characters is required before downloading a backup.', 'error')
    }
    return
  }
  try {
    const response = await api.get(`/admin/system/backups/${encodeURIComponent(filename)}`, {
      params: { reason },
      responseType: 'blob'
    })
    downloadBlob(new Blob([response.data], { type: 'application/sql' }), filename)
  } catch (e) {
    emit('notify', parseApiError(e, 'Failed to download backup'), 'error')
  }
}

const confirmRestore = async (backup) => {
  const dateStr = formatDate(backup.created)
  if (!(await askConfirm({
    title: 'Restore database',
    message: `RESTORE DATABASE: This will replace ALL current data with the snapshot from ${dateStr}. Filename: ${backup.filename}. This action cannot be undone.`,
    confirmLabel: 'Restore database',
    danger: true,
  }))) return
  if (!(await askConfirm({
    title: 'Final restore confirmation',
    message: 'All current data will be overwritten. Continue?',
    confirmLabel: 'Overwrite and restore',
    danger: true,
  }))) return
  restoreBackup(backup.filename)
}

const restoreBackup = async (filename) => {
  restoringBackup.value = true
  try {
    const { data } = await api.post('/admin/system/restore', { filename })
    emit('notify', data.message || 'Database restored successfully')
    emit('refresh-health')
    fetchBackups()
  } catch (e) {
    emit('notify', e.response?.data?.detail || 'Restore failed', 'error')
  } finally {
    restoringBackup.value = false
  }
}

const onRestoreUploadFile = (event) => {
  const file = event.target?.files?.[0] || null
  restoreUploadFile.value = file
  restoreUploadFileName.value = file?.name || ''
  restoreUploadMessage.value = ''
}

const uploadRestoreBackup = async () => {
  if (!restoreUploadFile.value) return
  const willRestore = restoreUploadImmediately.value

  if (willRestore) {
    if (!(await askConfirm({
      title: 'Restore from another system',
      message: 'RESTORE FROM ANOTHER SYSTEM: This will replace ALL current data with the uploaded snapshot. This action cannot be undone.',
      confirmLabel: 'Restore snapshot',
      danger: true,
    }))) return
    if (!(await askConfirm({
      title: 'Final restore confirmation',
      message: 'Every current account, course, and record will be overwritten. Continue?',
      confirmLabel: 'Overwrite and restore',
      danger: true,
    }))) return
  }

  restoreUploadBusy.value = true
  restoreUploadMessage.value = ''
  try {
    const form = new FormData()
    form.append('file', restoreUploadFile.value)
    form.append('restore_now', willRestore ? 'true' : 'false')
    const { data } = await api.post('/admin/system/restore/upload', form)
    restoreUploadMessage.value = data.message || 'Snapshot uploaded'
    emit('notify', data.message || 'Snapshot uploaded')
    fetchBackups()
    fetchActivityCalendar()
    if (data.restored) {
      emit('refresh-health')
      restoreUploadMessage.value +=
        ' If you were signed out, sign in with an account that exists in the restored snapshot.'
    }
    restoreUploadFile.value = null
    restoreUploadFileName.value = ''
  } catch (e) {
    emit('notify', parseApiError(e, 'Restore upload failed'), 'error')
  } finally {
    restoreUploadBusy.value = false
  }
}

const confirmDeleteBackup = async (backup) => {
  if (!(await askConfirm({
    title: 'Delete snapshot',
    message: `Delete snapshot "${backup.filename}"? This cannot be undone.`,
    confirmLabel: 'Delete snapshot',
    danger: true,
  }))) return
  deleteBackup(backup.filename)
}

const deleteBackup = async (filename) => {
  deletingBackup.value = filename
  try {
    await api.delete(`/admin/system/backups/${filename}`)
    emit('notify', 'Snapshot deleted')
    fetchBackups()
  } catch (e) {
    emit('notify', e.response?.data?.detail || 'Delete failed', 'error')
  } finally {
    deletingBackup.value = null
  }
}

const formatBackupSize = (bytes) => {
  if (bytes >= 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  return (bytes / 1024).toFixed(1) + ' KB'
}

const backupHeatmapData = computed(() => {
  const now = new Date()
  const oneYearAgo = new Date(now)
  oneYearAgo.setFullYear(oneYearAgo.getFullYear() - 1)
  oneYearAgo.setDate(oneYearAgo.getDate() - oneYearAgo.getDay())

  const days = calendarDays.value

  const backupTimestamps = []
  for (const b of backups.value) {
    backupTimestamps.push(new Date(b.created).getTime())
  }
  backupTimestamps.sort()
  const lastGlobalBackupTs = backupTimestamps.length
    ? backupTimestamps[backupTimestamps.length - 1] : 0
  const totalBackups = backupTimestamps.filter(
    (ts) => ts >= oneYearAgo.getTime()
  ).length

  const weeks = []
  let currentWeek = []
  const cursor = new Date(oneYearAgo)
  const startDow = cursor.getDay()
  for (let i = 0; i < startDow; i++) currentWeek.push(null)

  const monthLabels = []
  let lastMonth = -1
  let weekIdx = 0

  while (cursor <= now) {
    const m = cursor.getMonth()
    if (m !== lastMonth) {
      const names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
      monthLabels.push({ label: names[m], col: weekIdx + 1, span: 1, key: `${cursor.getFullYear()}-${m}` })
      lastMonth = m
    }
    const key = `${cursor.getFullYear()}-${String(cursor.getMonth()+1).padStart(2,'0')}-${String(cursor.getDate()).padStart(2,'0')}`
    const dayData = days[key] || {}
    const hasBackup = (dayData.backups || 0) > 0
    const hasChanges = (dayData.changes || 0) > 0
    const dayBackupTs = dayData.last_backup_ts ? new Date(dayData.last_backup_ts).getTime() : 0
    const dayChangeTs = dayData.last_change_ts ? new Date(dayData.last_change_ts).getTime() : 0

    let color = 'none'
    let tooltip = key + ': No activity'

    if (hasBackup && hasChanges && dayChangeTs > dayBackupTs) {
      color = 'split'
      tooltip = key + ': Backup created, but changes occurred after'
    } else if (hasBackup) {
      color = 'green'
      tooltip = key + ': Snapshot created'
    } else if (hasChanges && dayChangeTs > lastGlobalBackupTs) {
      color = 'yellow'
      tooltip = key + ': System changes (not yet backed up)'
    } else if (hasChanges) {
      color = 'none'
      tooltip = key + ': System changes (covered by later backup)'
    }

    currentWeek.push({ date: key, color, tooltip })

    if (cursor.getDay() === 6) {
      weeks.push(currentWeek)
      currentWeek = []
      weekIdx++
    }
    cursor.setDate(cursor.getDate() + 1)
  }
  if (currentWeek.length > 0) {
    while (currentWeek.length < 7) currentWeek.push(null)
    weeks.push(currentWeek)
  }

  for (let i = 1; i < monthLabels.length; i++) {
    monthLabels[i-1].span = monthLabels[i].col - monthLabels[i-1].col
  }
  if (monthLabels.length > 0) {
    monthLabels[monthLabels.length-1].span = weeks.length - monthLabels[monthLabels.length-1].col + 1
  }

  return { weeks, monthLabels, totalBackups }
})

onMounted(() => {
  fetchBackups()
  fetchActivityCalendar()
})
</script>

<style scoped>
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
.panel-section {
  margin-bottom: 1.5rem;
}

/* Expand Button */
.expand-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: transparent;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  padding: 0;
  margin-bottom: 1rem;
}

.expand-icon {
  width: 16px;
  height: 16px;
  transition: transform 0.2s ease;
}

.expand-icon--open {
  transform: rotate(90deg);
}

/* Forms */
.create-form {
  background: var(--bg-tertiary);
  border-radius: 8px;
  padding: 1rem;
}

.form-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
  cursor: pointer;
}

.checkbox-label input {
  accent-color: var(--accent);
}

/* Tables */
.table-container {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 0.5rem 0.75rem;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.data-table th {
  font-size: 0.6875rem;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.data-table td {
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.data-table--compact td {
  padding: 0.625rem 1rem;
  font-size: 0.8125rem;
}

.cell-muted {
  color: var(--text-muted);
}

.cell-mono {
  font-family: monospace;
  font-size: 0.8125rem;
}

/* Backup actions */
.backup-actions {
  display: flex;
  gap: 0.4rem;
  justify-content: flex-end;
  flex-wrap: wrap;
}

.file-name {
  margin: 0;
  word-break: break-all;
  font-size: 0.75rem;
}

.btn--xs {
  font-size: 0.7rem;
  padding: 0.25rem 0.5rem;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}

.btn--warning {
  background: rgba(251, 191, 36, 0.15);
  color: var(--warning);
  border: 1px solid rgba(251, 191, 36, 0.3);
}

.btn--warning:hover {
  background: rgba(251, 191, 36, 0.25);
  border-color: var(--warning);
}

/* Restore overlay */
.restore-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.restore-overlay-content {
  text-align: center;
  color: var(--text-primary, #e2e8f0);
  background: var(--bg-secondary, #1e293b);
  padding: 2.5rem 3rem;
  border-radius: 12px;
  border: 1px solid var(--border-color, #334155);
}

.restore-overlay-content p {
  margin-top: 1rem;
  font-size: 1rem;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color, #334155);
  border-top-color: var(--accent, #38bdf8);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Backup Heatmap */
.backup-heatmap-card {
  background: var(--bg-tertiary, #0f172a);
  border: 1px solid var(--border-color, #1e293b);
  border-radius: 8px;
  padding: 1rem 1.25rem;
  margin-bottom: 1.25rem;
}

.backup-heatmap-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.backup-heatmap-title {
  font-size: 0.8125rem;
  color: var(--text-secondary, #94a3b8);
}

.backup-heatmap-legend {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.6875rem;
}

.heatmap-swatch {
  width: 10px;
  height: 10px;
  border-radius: 2px;
}

.heatmap-swatch--green { background: #39d353; }
.heatmap-swatch--yellow { background: #d4a017; }
.heatmap-swatch--split {
  background: linear-gradient(135deg, #39d353 45%, #d4a017 55%);
}

.backup-heatmap-scroll {
  overflow-x: auto;
  overflow-y: visible;
  padding-bottom: 4px;
}

.backup-heatmap-grid {
  display: inline-flex;
  gap: 4px;
  min-width: min-content;
}

.heatmap-day-labels {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding-top: 22px;
  flex-shrink: 0;
}

.heatmap-day-labels span {
  height: 11px;
  font-size: 0.5625rem;
  line-height: 11px;
  color: var(--text-muted, #64748b);
  text-align: right;
  padding-right: 6px;
  min-width: 26px;
}

.heatmap-columns {
  min-width: 0;
}

.heatmap-month-labels {
  display: grid;
  grid-auto-columns: 14px;
  grid-auto-flow: column;
  height: 18px;
  margin-bottom: 3px;
  font-size: 0.625rem;
  color: var(--text-muted, #64748b);
  white-space: nowrap;
  overflow: visible;
}

.heatmap-cells {
  display: flex;
  gap: 3px;
}

.heatmap-week {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.heatmap-cell {
  width: 11px;
  height: 11px;
  border-radius: 2px;
  cursor: default;
}

.heatmap-cell--empty {
  visibility: hidden;
}

.heatmap-cell--none { background: #161b22; }
.heatmap-cell--green { background: #39d353; }
.heatmap-cell--yellow { background: #d4a017; }
.heatmap-cell--split {
  background: linear-gradient(135deg, #39d353 45%, #d4a017 55%);
}

.heatmap-cell:not(.heatmap-cell--empty):not(.heatmap-cell--none):hover {
  outline: 1px solid rgba(255,255,255,0.5);
  outline-offset: -1px;
}

/* Slide transition for the upload form */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
  overflow: hidden;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  max-height: 0;
}

.slide-enter-to,
.slide-leave-from {
  max-height: 300px;
}
</style>
