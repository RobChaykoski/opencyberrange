<template>
<SecuritySignalsCard />

<section
  v-if="releaseCheck"
  class="release-panel"
  :class="`release-panel--${releaseCheck.status}`"
  aria-labelledby="release-panel-title"
>
  <div class="release-panel__head">
    <div>
      <h3 id="release-panel-title" class="section-title">Release status</h3>
      <p class="release-panel__message">{{ releaseCheck.message }}</p>
    </div>
    <div class="release-panel__actions">
      <a
        v-if="releaseCheck.release_url"
        :href="safeHttpUrl(releaseCheck.release_url)"
        target="_blank"
        rel="noopener noreferrer"
        class="btn btn--secondary btn--sm"
      >
        Release notes
      </a>
      <button
        type="button"
        class="btn btn--secondary btn--sm"
        :disabled="releaseCheckLoading"
        @click="fetchReleaseCheck(true)"
      >
        {{ releaseCheckLoading ? 'Checking...' : 'Check again' }}
      </button>
    </div>
  </div>

  <div class="release-panel__meta">
    <span class="security-badge">Installed {{ releaseCheck.installed_normalised || releaseCheck.installed }}</span>
    <span v-if="releaseCheck.latest" class="security-badge">Latest {{ releaseCheck.latest_normalised || releaseCheck.latest }}</span>
    <span class="release-panel__pill" :class="`release-panel__pill--${releaseCheck.status}`">
      {{ releaseStatusLabel }}
    </span>
    <span v-if="releaseCheck.stale" class="release-panel__stale">Last successful check</span>
  </div>

  <div v-if="releaseCheck.status === 'behind'" class="release-panel__upgrade">
    <button
      type="button"
      class="expand-btn"
      :aria-expanded="releasePanelOpen"
      @click="releasePanelOpen = !releasePanelOpen"
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="expand-icon" :class="{ 'expand-icon--open': releasePanelOpen }">
        <polyline points="9 18 15 12 9 6" />
      </svg>
      Upgrade path
    </button>
    <div v-if="releasePanelOpen" class="release-panel__path">
      <p>{{ releaseCheck.upgrade?.summary }}</p>
      <ol>
        <li v-for="command in releaseCheck.upgrade?.commands || []" :key="command">
          <code>{{ command }}</code>
        </li>
      </ol>
      <p class="release-panel__note">{{ releaseCheck.upgrade?.note }}</p>
      <div class="release-panel__links">
        <a :href="releaseDocUrl(releaseCheck.upgrade?.runbook)" target="_blank" rel="noopener noreferrer">Deployment runbook</a>
        <a :href="releaseDocUrl(releaseCheck.upgrade?.readiness)" target="_blank" rel="noopener noreferrer">Production readiness</a>
        <a :href="releaseDocUrl(releaseCheck.upgrade?.releases)" target="_blank" rel="noopener noreferrer">Release history</a>
      </div>
      <p class="release-panel__note">{{ releaseCheck.upgrade?.rollback }}</p>
    </div>
  </div>
  <p v-if="releaseCheckError" class="release-panel__error" role="alert">{{ releaseCheckError }}</p>
</section>

<!-- This instance (always local; does not require the HA collector) -->
<InstanceStatusCard
  :identity="instanceIdentity"
  :ha-available="Boolean(haStatus?.available)"
  :loading="instanceIdentityLoading"
  @refresh="fetchInstanceIdentity"
/>
<!-- Minimal status (default; plain-language, install-aware, this-install only) -->
<HaStatusCard
  :status="haStatus"
  :loading="haStatusLoading"
  @refresh="fetchHaStatus"
/>
<p v-if="haStatusError" class="release-panel__error" role="alert">
  {{ haStatusError }}
</p>
<div class="panel-header">
  <h3 class="section-title">Status</h3>
  <button @click="fetchSystemStatus" :disabled="systemStatusLoading" class="btn btn--secondary btn--sm">
    {{ systemStatusLoading ? 'Checking...' : 'Refresh' }}
  </button>
</div>
<div v-if="systemStatusLoading && !systemStatus.items" class="empty-state">Checking status...</div>
<div v-else-if="systemStatus.items">
  <div v-if="systemStatus.overall === 'ok'" class="health-inline">
    <span class="health-dot health-dot--green"></span>
    <span class="health-inline__text">All good</span>
  </div>
  <div v-else class="security-overall" :class="`security-overall--${systemStatus.overall}`">
    {{ systemStatus.overall === 'warning' ? 'Some items need attention' : 'Action needed' }}
  </div>
  <div class="security-checks-grid">
    <div v-for="item in systemStatus.items" :key="item.name" class="security-check-card" :class="`security-check-card--${item.status}`">
      <div class="security-check-header">
        <span class="security-check-icon">
          <template v-if="item.status === 'ok'">&#10003;</template>
          <template v-else-if="item.status === 'warning'">&#9888;</template>
          <template v-else>&#10007;</template>
        </span>
        <span class="security-check-name">{{ item.name }}</span>
      </div>
      <div class="security-check-detail">{{ item.detail }}</div>
      <div v-if="item.commands && item.commands.length" class="security-check-commands">
        <code v-for="cmd in item.commands" :key="cmd">{{ cmd }}</code>
      </div>
      <button
        v-if="item.name === 'Data integrity'"
        type="button"
        class="btn btn--secondary btn--xs security-check-action"
        @click="emit('open-integrity')"
      >
        Open Integrity
      </button>
    </div>
  </div>
</div>
</template>

<script setup>
// System → Health. Owns the install-aware status view: the release panel (shared
// state in useReleaseCheck, because the shell banner needs it too), this
// instance's identity, the minimal HA card, and the detailed status grid.
// The parent keeps the top-of-page health dot in sync through @status-loaded.
import { onMounted, ref } from 'vue'

import api from '../api/axios'
import { useReleaseCheck } from '../composables/useReleaseCheck'
import { safeHttpUrl } from '../utils/url'

import HaStatusCard from './HaStatusCard.vue'
import InstanceStatusCard from './InstanceStatusCard.vue'
import SecuritySignalsCard from './SecuritySignalsCard.vue'

const emit = defineEmits(['open-integrity', 'status-loaded', 'notify'])

const {
  releaseCheck,
  releaseCheckLoading,
  releaseCheckError,
  releasePanelOpen,
  releaseStatusLabel,
  releaseDocUrl,
  fetchReleaseCheck,
} = useReleaseCheck()

const systemStatus = ref({})
const systemStatusLoading = ref(false)
const haStatus = ref(null)
const haStatusLoading = ref(false)
const haStatusError = ref('')
const instanceIdentity = ref(null)
const instanceIdentityLoading = ref(false)

const fetchSystemStatus = async () => {
  systemStatusLoading.value = true
  try {
    const { data } = await api.get('/admin/system/status')
    systemStatus.value = data
    // Keep the shell's health dot in sync: a user refreshing health here
    // expects the summary card to match, not lag until the next poll.
    emit('status-loaded')
  } catch {
    emit('notify', 'Failed to load status', 'error')
  } finally {
    systemStatusLoading.value = false
  }
}

const fetchInstanceIdentity = async () => {
  instanceIdentityLoading.value = true
  try {
    const { data } = await api.get('/admin/system/identity')
    instanceIdentity.value = data
  } catch {
    // Older backends may not expose the endpoint; the card stays hidden.
    instanceIdentity.value = null
  } finally {
    instanceIdentityLoading.value = false
  }
}

const fetchHaStatus = async () => {
  haStatusLoading.value = true
  haStatusError.value = ''
  try {
    const { data } = await api.get('/admin/system/ha')
    haStatus.value = data
  } catch (e) {
    // The HA endpoint is optional on single-node installs; never block the
    // rest of the health page on it.
    haStatusError.value =
      e.response?.data?.detail || 'Unable to load high-availability status'
  } finally {
    haStatusLoading.value = false
  }
}

const refresh = () => {
  fetchSystemStatus()
  fetchInstanceIdentity()
  fetchHaStatus()
}

defineExpose({ refresh })

onMounted(refresh)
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
.empty-state {
  color: var(--text-muted);
  text-align: center;
  padding: 2rem;
  font-size: 0.9rem;
}

.release-panel {
  display: grid;
  gap: 0.65rem;
  margin-bottom: 1rem;
  padding: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.release-panel--behind {
  border-left: 4px solid var(--warning);
}

.release-panel--current {
  border-left: 4px solid var(--success);
}

.release-panel--ahead,
.release-panel--unknown {
  border-left: 4px solid var(--text-muted);
}

.release-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.release-panel__message {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.82rem;
  line-height: 1.5;
}

.release-panel__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.release-panel__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.release-panel__pill {
  display: inline-flex;
  align-items: center;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
}

.release-panel__pill--behind {
  color: var(--warning);
  background: color-mix(in srgb, var(--warning) 14%, transparent);
}

.release-panel__pill--current {
  color: var(--success);
  background: var(--success-bg);
}

.release-panel__pill--ahead,
.release-panel__pill--unknown {
  color: var(--text-muted);
  background: var(--bg-primary);
}

.release-panel__stale,
.release-panel__note {
  color: var(--text-muted);
  font-size: 0.78rem;
}

.release-panel__upgrade {
  display: grid;
  gap: 0.5rem;
}

.release-panel__path {
  display: grid;
  gap: 0.55rem;
}

.release-panel__path ol {
  display: grid;
  gap: 0.35rem;
  margin: 0;
  padding-left: 1.2rem;
}

.release-panel__path code {
  display: block;
  padding: 0.4rem 0.5rem;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  font-size: 0.75rem;
}

.release-panel__links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  font-size: 0.8rem;
}

.release-panel__error {
  margin: 0;
  color: var(--danger);
  font-size: 0.8rem;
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

/* Security Audit */
.security-overall {
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  margin-bottom: 1rem;
  font-size: 0.875rem;
}

.security-overall--ok {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid #166534;
  color: var(--success);
}

.security-overall--warning {
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid #854d0e;
  color: var(--warning);
}

.security-overall--error {
  background: var(--danger-bg);
  border: 1px solid #991b1b;
  color: var(--danger);
}

/* Health dots (shared with the shell, duplicated here because scoped styles
   stop at the component boundary). */
.health-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.health-dot--green {
  background: var(--success);
  box-shadow: 0 0 4px rgba(74, 222, 128, 0.4);
}

/* Compact inline health indicator (replaces big green banners when OK) */
.health-inline {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0;
  margin-bottom: 0.75rem;
}

.health-inline__text {
  font-size: 0.8125rem;
  color: var(--text-muted);
  font-weight: 500;
}

.security-checks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 0.75rem;
}

.security-check-card {
  background: var(--bg-secondary, #1e293b);
  border: 1px solid var(--border-color, #334155);
  border-radius: 0.5rem;
  padding: 1rem;
  border-left: 3px solid;
}

.security-check-card--ok {
  border-left-color: var(--success);
}

.security-check-card--warning {
  border-left-color: var(--warning);
}

.security-check-card--error {
  border-left-color: var(--danger);
}

.security-check-card--info {
  border-left-color: var(--accent);
}

.security-check-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.security-check-icon {
  font-size: 1rem;
  width: 1.25rem;
  text-align: center;
}

.security-check-card--ok .security-check-icon { color: var(--success); }
.security-check-card--warning .security-check-icon { color: var(--warning); }
.security-check-card--error .security-check-icon { color: var(--danger); }
.security-check-card--info .security-check-icon { color: var(--accent-text); }

.security-check-name {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 0.875rem;
}

.security-check-detail {
  font-size: 0.8125rem;
  color: var(--text-secondary);
  line-height: 1.4;
}

.security-check-commands {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  margin-top: 0.6rem;
}

.security-check-commands code {
  display: block;
  padding: 0.4rem 0.55rem;
  border: 1px solid var(--border-color, #334155);
  border-radius: 0.35rem;
  background: var(--bg-primary, #0f172a);
  color: var(--text-primary);
  font-size: 0.75rem;
  line-height: 1.35;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.security-check-action {
  margin-top: 0.6rem;
}
</style>
