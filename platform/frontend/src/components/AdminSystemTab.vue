<template>
<div class="panel">
  <div class="system-tab-head">
    <h2 class="panel-title" style="margin-bottom: 1rem;">System</h2>
    <button type="button" class="btn btn--secondary btn--sm" @click="emit('open-disk')">
      Disk Management
    </button>
  </div>
  <div class="sub-tabs">
    <button @click="subTab = 'health'" :class="['sub-tab', { active: subTab === 'health' }]">Health</button>
    <button @click="subTab = 'metrics'" :class="['sub-tab', { active: subTab === 'metrics' }]">Metrics</button>
    <button @click="subTab = 'integrity'" :class="['sub-tab', { active: subTab === 'integrity' }]">Integrity</button>
    <button @click="subTab = 'backups'" :class="['sub-tab', { active: subTab === 'backups' }]">Backups</button>
    <button @click="subTab = 'software'" :class="['sub-tab', { active: subTab === 'software' }]">Software</button>
    <button v-if="exerciseTester" @click="subTab = 'tester'" :class="['sub-tab', { active: subTab === 'tester' }]">Exercise Tester</button>
    <button v-if="stressTester" @click="subTab = 'stress'" :class="['sub-tab', { active: subTab === 'stress' }]">Stress Tester</button>
  </div>

  <!-- Health Sub-tab -->
  <AdminSystemHealthPanel
    v-if="subTab === 'health'"
    ref="healthRef"
    @open-integrity="subTab = 'integrity'"
    @status-loaded="emit('status-loaded')"
    @notify="(...args) => emit('notify', ...args)"
  />

  <!-- Metrics Sub-tab -->
  <AdminSystemMetricsPanel v-if="subTab === 'metrics'" />

  <!-- Integrity Sub-tab -->
  <AdminSystemIntegrityPanel v-if="subTab === 'integrity'" />

  <!-- Backups Sub-tab -->
  <AdminSystemBackupsPanel
    v-if="subTab === 'backups'"
    @notify="(...args) => emit('notify', ...args)"
    @refresh-health="refreshHealth"
  />

  <!-- Software Sub-tab -->
  <AdminSystemSoftwarePanel v-if="subTab === 'software'" />

  <!-- Exercise Tester Sub-tab -->
  <AdminSystemTesterPanel v-if="subTab === 'tester'" />

  <!-- Stress Tester Sub-tab -->
  <AdminSystemStressPanel
    v-if="subTab === 'stress'"
    ref="stressRef"
    @notify="(...args) => emit('notify', ...args)"
  />
</div>
</template>

<script setup>
// The System tab shell: the sub-tab strip and the seven panels. Each panel owns
// its own fetch and state; this component only decides which one is mounted and
// forwards the two things the page cares about (a toast channel and the header
// health dot). The selected sub-tab lives in useSystemTab so the page's entry
// points can set it before this mounts.
import { ref } from 'vue'

import { useModules } from '../composables/useModules'
import { useSystemTab } from '../composables/useSystemTab'

import AdminSystemBackupsPanel from './AdminSystemBackupsPanel.vue'
import AdminSystemHealthPanel from './AdminSystemHealthPanel.vue'
import AdminSystemIntegrityPanel from './AdminSystemIntegrityPanel.vue'
import AdminSystemMetricsPanel from './AdminSystemMetricsPanel.vue'
import AdminSystemSoftwarePanel from './AdminSystemSoftwarePanel.vue'
import AdminSystemStressPanel from './AdminSystemStressPanel.vue'
import AdminSystemTesterPanel from './AdminSystemTesterPanel.vue'

const emit = defineEmits(['notify', 'status-loaded', 'open-disk'])

const { subTab } = useSystemTab()
const { exerciseTester, stressTester } = useModules()

const healthRef = ref(null)
const stressRef = ref(null)

// Used after a snapshot or restore: the health view's last-backup age changes.
const refreshHealth = () => {
  healthRef.value?.refresh()
}

defineExpose({ refreshHealth, refreshStress: () => stressRef.value?.refresh() })
</script>

<style scoped>
.system-tab-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

/* Panel */
.panel {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid var(--border-color);
}
.panel-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}
.sub-tabs {
  display: flex;
  gap: 0.25rem;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border-color);
}
.sub-tab {
  background: none;
  border: none;
  color: var(--text-muted);
  padding: 0.6rem 1rem;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}
.sub-tab:hover {
  color: var(--text-primary);
}
.sub-tab.active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}
</style>
