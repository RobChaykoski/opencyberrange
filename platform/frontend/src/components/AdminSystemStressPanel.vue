<template>
<div class="panel-header">
  <h3 class="section-title">Stress Tester</h3>
</div>

<!-- Controls -->
<div style="display: flex; gap: 1rem; align-items: flex-end; flex-wrap: wrap; margin-bottom: 1rem;">
  <div class="form-group" style="margin-bottom: 0;">
    <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Level</label>
    <select aria-label="Level" v-model.number="stressLevel" class="form-input form-input--sm" style="width: 180px;" :disabled="stressRunning">
      <option :value="1">1 - API Only</option>
      <option :value="2">2 - Auth + API</option>
      <option :value="3">3 - Full Load (Docker)</option>
      <option :value="4">4 - RangeBox VNC Load</option>
    </select>
  </div>
  <div class="form-group" style="margin-bottom: 0;">
    <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Users</label>
    <input aria-label="Users" v-model.number="stressUsers" type="number" min="1" max="200" class="form-input form-input--sm" style="width: 80px;" :disabled="stressRunning" />
  </div>
  <div v-if="stressLevel === 3 || stressLevel === 4" class="form-group" style="margin-bottom: 0;">
    <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Concurrent Spawns</label>
    <input aria-label="Concurrent Spawns" v-model.number="stressConcurrentSpawns" type="number" min="1" max="20" class="form-input form-input--sm" style="width: 80px;" :disabled="stressRunning" />
  </div>
  <div style="display: flex; gap: 0.5rem;">
    <button @click="runStressTest" class="btn btn--primary btn--sm" :disabled="stressRunning">
      {{ stressRunning ? 'Running...' : 'Run Test' }}
    </button>
    <button v-if="stressRunning" @click="cancelStressTest" class="btn btn--danger btn--sm">
      Cancel
    </button>
    <button @click="downloadStressReport" class="btn btn--secondary btn--sm" :disabled="stressRunning || !stressResults" title="Download PDF report">
      PDF Report
    </button>
    <button @click="stressCleanup" class="btn btn--secondary btn--sm" :disabled="stressRunning" title="Remove leftover test users from the database">
      Cleanup
    </button>
  </div>
</div>

<div style="font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 1rem;">
  Test accounts are created for the run and removed automatically when it finishes. Cleanup removes accounts left behind by an interrupted or older run.
</div>

<div v-if="stressLevel === 3" style="background: rgba(234, 179, 8, 0.1); border: 1px solid rgba(234, 179, 8, 0.3); border-radius: 0.5rem; padding: 0.5rem 0.75rem; margin-bottom: 1rem; font-size: 0.8rem; color: var(--warning);">
  <strong>Warning:</strong> Level 3 pre-spawns Docker containers for all users before the timed test. Only run on an idle system. The pre-spawn and cleanup phases are not timed.
</div>
<div v-if="stressLevel === 4" style="background: rgba(234, 179, 8, 0.1); border: 1px solid rgba(234, 179, 8, 0.3); border-radius: 0.5rem; padding: 0.5rem 0.75rem; margin-bottom: 1rem; font-size: 0.8rem; color: var(--warning);">
  <strong>Warning:</strong> Level 4 spawns standalone RangeBoxes and opens VNC WebSocket connections to each one. Measures VNC frame latency, throughput, and host resource usage. Only run on an idle system.
</div>

<!-- Results Table -->
<div v-if="stressResults && stressResults.endpoints && stressResults.endpoints.length" style="margin-bottom: 1rem;">
  <div style="overflow-x: auto;">
    <table class="data-table">
      <thead>
        <tr>
          <th scope="col">Endpoint</th>
          <th style="text-align: right;">Calls</th>
          <th style="text-align: right;">Typical</th>
          <th style="text-align: right;">Slow</th>
          <th style="text-align: right;">Worst</th>
          <th style="text-align: right;">Errors</th>
          <th style="text-align: center;">Status</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="ep in stressResults.endpoints" :key="ep.endpoint">
          <td style="font-family: monospace; font-size: 0.8rem;">{{ ep.endpoint }}</td>
          <td style="text-align: right;">{{ ep.calls }}</td>
          <td style="text-align: right; font-family: monospace;">{{ ep.p50.toFixed(3) }}s</td>
          <td style="text-align: right; font-family: monospace;" :style="ep.p95 > 2 ? 'color: var(--danger)' : ''">{{ ep.p95.toFixed(3) }}s</td>
          <td style="text-align: right; font-family: monospace;" :style="ep.p99 > 2 ? 'color: var(--danger)' : ''">{{ ep.p99.toFixed(3) }}s</td>
          <td style="text-align: right;" :style="ep.errors > 0 ? 'color: var(--danger)' : ''">{{ ep.errors }}</td>
          <td style="text-align: center;">
            <span :style="{ color: ep.passed ? '#22c55e' : '#ef4444', fontWeight: 600 }">{{ ep.passed ? 'PASS' : 'FAIL' }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>

  <!-- Summary -->
  <div style="margin-top: 0.75rem; display: flex; gap: 1rem; flex-wrap: wrap;">
    <div style="background: rgba(30,41,59,0.5); border-radius: 0.5rem; padding: 0.5rem 0.75rem; font-size: 0.8rem;">
      Total: <strong>{{ stressResults.total_calls }}</strong> calls in <strong>{{ stressResults.duration_seconds }}s</strong>
    </div>
    <div :style="{ background: stressResults.error_rate_passed ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.error_rate_passed ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
      {{ stressResults.error_rate_passed ? 'PASS' : 'FAIL' }} — Error rate: <strong>{{ stressResults.error_rate }}%</strong> (threshold: 5%)
    </div>
    <div :style="{ background: stressResults.all_thresholds_passed ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.all_thresholds_passed ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
      {{ stressResults.all_thresholds_passed ? 'PASS' : 'FAIL' }} — {{ stressResults.all_thresholds_passed ? 'All endpoints within thresholds' : 'Some endpoints exceeded thresholds' }}
    </div>
    <div v-if="stressResults.prespawn_total" :style="{ background: stressResults.prespawn_pass ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.prespawn_pass ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
      {{ stressResults.prespawn_pass ? 'PASS' : 'FAIL' }} — Pre-spawn: <strong>{{ stressResults.prespawn_succeeded }}/{{ stressResults.prespawn_total }}</strong> {{ stressResults.level === 4 ? 'RangeBoxes' : 'labs' }}
      <span v-if="stressResults.prespawn_failed > 0" style="color: var(--warning);"> ({{ stressResults.prespawn_failed }} failed)</span>
    </div>
    <div v-if="stressResults.host_cpu_pct != null" style="background: rgba(30,41,59,0.5); border-radius: 0.5rem; padding: 0.5rem 0.75rem; font-size: 0.8rem;">
      Host CPU: <strong :style="stressResults.host_cpu_pct > 85 ? 'color: var(--danger)' : ''">{{ stressResults.host_cpu_pct }}%</strong> &nbsp; Memory: <strong>{{ stressResults.host_mem_pct }}%</strong>
    </div>
  </div>
</div>

<!-- Terminal -->
<div class="diagnostics-terminal">
  <div class="diagnostics-terminal-header">
    <span class="diagnostics-terminal-dot" :class="{ 'diagnostics-terminal-dot--active': stressRunning }"></span>
    <span class="diagnostics-terminal-label">ocr-stress-tester</span>
    <template v-if="stressRunning">
      <span v-if="stressPhase" class="tester-phase-label" style="margin-left: 0.5rem; font-size: 0.7rem; color: var(--accent-text); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">
        {{ stressPhase === 'prespawn' ? 'Pre-spawning' : stressPhase === 'timed' ? 'Testing' : stressPhase === 'cleanup' ? 'Cleaning up' : '' }}
      </span>
      <template v-if="stressProgressTotal > 0">
        <span class="tester-progress-text">{{ stressProgressCompleted }}/{{ stressProgressTotal }}</span>
        <div class="tester-progress-bar">
          <div class="tester-progress-fill" :style="{ width: Math.round(stressProgressCompleted / stressProgressTotal * 100) + '%' }"></div>
        </div>
        <span class="tester-progress-pct">{{ Math.round(stressProgressCompleted / stressProgressTotal * 100) }}%</span>
      </template>
    </template>
  </div>
  <div class="diagnostics-terminal-body" ref="stressTerminalRef" style="max-height: 400px;">
    <div v-if="!stressSections.length && !stressRunning" class="diagnostics-empty">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
        <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
      </svg>
      <p>Configure options and click <strong>Run Test</strong> to stress test the platform.</p>
    </div>

    <div v-for="(line, idx) in stressSections" :key="idx" class="diagnostics-line">
      <span class="diagnostics-line-time">{{ line.timestamp }}</span>
      <span class="diagnostics-line-level" :class="'diagnostics-level--' + line.level">
        [{{ line.level === 'ok' ? 'PASS' : line.level === 'error' ? 'FAIL' : line.level === 'warning' ? 'WARN' : 'INFO' }}]
      </span>
      <span class="diagnostics-line-msg">{{ line.message }}</span>
    </div>

    <div v-if="stressRunning" class="diagnostics-cursor">_</div>
  </div>
</div>
</template>

<script setup>
// System → Stress Tester. Owns the level/user controls, the run and cancel
// actions, the live event polling, the results table, the PDF export, and the
// cleanup. It reattaches to an active run on mount, so leaving the sub-tab
// during a run is safe: the backend keeps going and the panel rejoins it.
import { nextTick, onMounted, onUnmounted, ref } from 'vue'

import api from '../api/axios'
import { downloadBlob } from '../utils/download'
import { requireExportReason } from '../utils/exportReason'
import { useConfirm } from '../composables/useConfirm'

const emit = defineEmits(['notify'])
const { confirm: askConfirm } = useConfirm()

const stressLevel = ref(1)
const stressUsers = ref(45)
const stressConcurrentSpawns = ref(5)
const stressRunning = ref(false)
const stressRunId = ref(null)
const stressSections = ref([])
const stressResults = ref(null)
const stressTerminalRef = ref(null)
const stressProgressCompleted = ref(0)
const stressProgressTotal = ref(0)
const stressPhase = ref(null)

let stressPollTimer = null

const runStressTest = async () => {
  stressRunning.value = true
  stressRunId.value = null
  stressSections.value = []
  stressResults.value = null
  stressProgressCompleted.value = 0
  stressProgressTotal.value = 0
  stressPhase.value = null

  try {
    const payload = {
      level: stressLevel.value,
      users: stressUsers.value,
      concurrent_spawns: stressConcurrentSpawns.value,
    }
    const res = await api.post('/admin/stress-test', payload)
    stressRunId.value = res.data.run_id
    stressProgressTotal.value = res.data.users
    startStressPolling(res.data.run_id)
  } catch (e) {
    emit('notify', `Stress test failed: ${e.response?.data?.detail || e.message}`, 'error')
    stressRunning.value = false
  }
}

const startStressPolling = (runId) => {
  if (stressPollTimer) { clearTimeout(stressPollTimer); stressPollTimer = null }
  let afterIdx = 0

  const poll = async () => {
    try {
      const res = await api.get(`/admin/stress-test/events/${runId}`, { params: { after: afterIdx } })
      const { events, status, event_count, results } = res.data
      if (events && events.length) {
        for (const event of events) {
          if (event.type === 'line') {
            stressSections.value.push(event)
          } else if (event.type === 'phase') {
            stressPhase.value = event.phase
            // Reset progress bar when entering timed phase
            if (event.phase === 'timed') {
              stressProgressCompleted.value = 0
            }
          } else if (event.type === 'progress') {
            stressProgressCompleted.value = event.completed || 0
            stressProgressTotal.value = event.total || stressProgressTotal.value
          } else if (event.type === 'endpoint_result') {
            // Update results table in real time
            if (!stressResults.value) {
              stressResults.value = { endpoints: [], total_calls: 0, total_errors: 0, error_rate: 0, error_rate_passed: true, all_thresholds_passed: true, duration_seconds: 0 }
            }
            // Check if endpoint already exists (shouldn't, but be safe)
            const existing = stressResults.value.endpoints.find(e => e.endpoint === event.endpoint)
            if (!existing) {
              stressResults.value.endpoints.push({
                endpoint: event.endpoint,
                calls: event.calls,
                p50: event.p50,
                p95: event.p95,
                p99: event.p99,
                errors: event.errors,
                passed: event.passed,
              })
            }
          } else if (event.type === 'complete' && event.results) {
            stressResults.value = event.results
          }
        }
        // Auto-scroll terminal
        nextTick(() => {
          if (stressTerminalRef.value) {
            stressTerminalRef.value.scrollTop = stressTerminalRef.value.scrollHeight
          }
        })
      }
      afterIdx = event_count

      // If results came with the response (for completed runs)
      if (results && status !== 'running') {
        stressResults.value = results
      }

      if (status !== 'running') {
        stressRunning.value = false
        stressPollTimer = null
        return
      }
    } catch (e) {
      console.error('Stress test poll error:', e)
    }
    stressPollTimer = setTimeout(poll, 2000)
  }
  poll()
}

const cancelStressTest = async () => {
  if (stressRunId.value) {
    try {
      await api.post('/admin/stress-test/cancel', { run_id: stressRunId.value })
      emit('notify', 'Cancelling stress test...')
    } catch (e) {
      console.error('Cancel stress test failed', e)
    }
  }
}

const checkActiveStressTest = async () => {
  try {
    const res = await api.get('/admin/stress-test/active')
    if (res.data.run_id && res.data.status === 'running') {
      stressRunning.value = true
      stressRunId.value = res.data.run_id
      stressProgressTotal.value = res.data.users
      stressSections.value = []
      stressResults.value = null
      startStressPolling(res.data.run_id)
      return
    }
    // No active test — try to restore last completed results
    if (!stressResults.value) {
      const last = await api.get('/admin/stress-test/last-result')
      if (last.data.results) {
        stressResults.value = last.data.results
        stressLevel.value = last.data.level || 1
        stressUsers.value = last.data.users || 45
      }
    }
  } catch { /* optional endpoint on older backends */ }
}

const downloadStressReport = async () => {
  if (!stressResults.value) return
  const reason = await requireExportReason('Why are you exporting this stress test report?')
  if (!reason) return
  try {
    const res = await api.post('/admin/stress-test/report', stressResults.value, {
      params: { reason },
      responseType: 'blob'
    })
    const now = new Date()
    const ts = String(now.getMonth()+1).padStart(2,'0') + String(now.getDate()).padStart(2,'0') + now.getFullYear() + '_' + String(now.getHours()).padStart(2,'0') + String(now.getMinutes()).padStart(2,'0')
    const lvl = stressLevel.value || stressResults.value?.level || 1
    downloadBlob(new Blob([res.data], { type: 'application/pdf' }), `${ts}_Type${lvl}_StressTest.pdf`)
  } catch (e) {
    console.error('Failed to download stress test report', e)
    emit('notify', 'Failed to generate report PDF', 'error')
  }
}

const stressCleanup = async () => {
  if (!(await askConfirm({
    title: 'Clean up stress test data',
    message: 'Remove all stress test users and data from the database?',
    confirmLabel: 'Remove data',
    danger: true,
  }))) return
  try {
    const res = await api.post('/admin/stress-test/cleanup')
    emit('notify', res.data.messages?.join('; ') || 'Cleanup complete')
  } catch (e) {
    emit('notify', `Cleanup failed: ${e.response?.data?.detail || e.message}`, 'error')
  }
}

const refresh = () => checkActiveStressTest()

defineExpose({ refresh })

onMounted(checkActiveStressTest)
onUnmounted(() => {
  if (stressPollTimer) {
    clearTimeout(stressPollTimer)
    stressPollTimer = null
  }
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

.diagnostics-terminal {
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  overflow: hidden;
  background: var(--bg-primary);
}

.diagnostics-terminal-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border-bottom: 1px solid #1e293b;
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.7rem;
  color: var(--text-secondary);
}

.diagnostics-terminal-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #475569;
  flex-shrink: 0;
}

.diagnostics-terminal-dot--active {
  background: #6aaa64;
  box-shadow: 0 0 6px rgba(106, 170, 100, 0.6);
}

.diagnostics-terminal-label {
  font-weight: 600;
  color: var(--text-primary);
}

/* Tester progress bar */
.tester-progress-text {
  color: var(--text-secondary);
  font-size: 0.65rem;
  margin-left: 0.5rem;
}
.tester-progress-bar {
  width: 120px;
  height: 6px;
  background: var(--bg-secondary);
  border-radius: 3px;
  overflow: hidden;
  flex-shrink: 0;
}
.tester-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #22c55e, #4ade80);
  border-radius: 3px;
  transition: width 0.4s ease;
}
.tester-progress-pct {
  color: var(--success);
  font-weight: 600;
  font-size: 0.65rem;
  min-width: 32px;
}

.diagnostics-terminal-body {
  padding: 0.75rem;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.75rem;
  line-height: 1.6;
}

.diagnostics-terminal-body::-webkit-scrollbar {
  width: 6px;
}
.diagnostics-terminal-body::-webkit-scrollbar-track {
  background: var(--bg-primary);
}
.diagnostics-terminal-body::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.diagnostics-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 3rem 1rem;
  color: var(--text-muted);
  text-align: center;
}

.diagnostics-empty p {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 0.85rem;
  margin: 0;
}

.diagnostics-line {
  display: flex;
  gap: 0.75rem;
  padding: 1px 0;
  white-space: nowrap;
}

.diagnostics-line-time {
  color: var(--text-muted);
  flex-shrink: 0;
}

.diagnostics-line-level {
  flex-shrink: 0;
  font-weight: 700;
  min-width: 48px;
}

.diagnostics-level--ok { color: #6aaa64; }
.diagnostics-level--info { color: var(--accent-text); }
.diagnostics-level--warning { color: #e8a735; }
.diagnostics-level--error { color: #d9534f; }

.diagnostics-line-msg {
  color: #cbd5e1;
  white-space: pre-wrap;
  word-break: break-word;
}

.diagnostics-cursor {
  color: #6aaa64;
  font-weight: 700;
  animation: diagnostics-blink 1s step-end infinite;
}

@keyframes diagnostics-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
</style>
