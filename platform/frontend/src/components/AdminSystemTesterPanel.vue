<template>
<div class="panel-header">
  <h3 class="section-title">Exercise Tester</h3>
</div>

<!-- Controls row: filters + actions -->
<div class="tester-controls">
  <div class="tester-filters">
    <div class="tester-filter-row">
      <select v-model="testerTrackFilter" class="form-select tester-track-select">
        <option value="">All Tracks</option>
        <option v-for="track in testerTracks" :key="track" :value="track">{{ track }}</option>
      </select>
      <select v-model="testerCategoryFilter" class="form-select tester-category-select">
        <option value="">All Categories</option>
        <option v-for="cat in testerCategories" :key="cat" :value="cat">{{ cat }}</option>
      </select>
      <select v-model="testerCourseFilter" class="form-select tester-course-select">
        <option value="">All Courses</option>
        <option v-for="course in testerCourses" :key="course.id" :value="course.id">{{ course.code }} - {{ course.name }}</option>
      </select>
      <select v-model="testerStatusFilter" class="form-select tester-status-select">
        <option value="">All Results</option>
        <option value="ok">Passed</option>
        <option value="warning">Warning</option>
        <option value="failed">Failed</option>
        <option value="untested">Untested</option>
      </select>
      <input
        v-model="testerSearchQuery"
        type="text"
        class="form-input tester-search"
        placeholder="Search labs..."
      />
      <span class="tester-selection-count">{{ testerLabSelection.filter(s => searchedTesterLabs.some(l => l.slug === s)).length }} selected</span>
    </div>

    <!-- Results summary bar -->
    <div v-if="Object.keys(results).length" class="tester-results-summary">
      <span class="tester-summary-item tester-summary-item--ok" :title="summary.passed + ' passed'">
        <span class="tester-status-dot tester-status-dot--ok"></span> {{ summary.passed }} passed
      </span>
      <span v-if="summary.warned" class="tester-summary-item tester-summary-item--warning" :title="summary.warned + ' warnings'">
        <span class="tester-status-dot tester-status-dot--warning"></span> {{ summary.warned }} warning{{ summary.warned !== 1 ? 's' : '' }}
      </span>
      <span v-if="summary.failed" class="tester-summary-item tester-summary-item--error" :title="summary.failed + ' failed'">
        <span class="tester-status-dot tester-status-dot--error"></span> {{ summary.failed }} failed
      </span>
      <span class="tester-summary-item tester-summary-item--total">{{ Object.keys(results).length }}/{{ testerLabList.length }} tested</span>
    </div>

    <!-- Checkbox lab picker -->
    <div class="tester-lab-picker">
      <template v-for="(lab, idx) in searchedTesterLabs" :key="lab.slug">
        <div
          v-if="testerCourseFilter && lab.week != null && (idx === 0 || searchedTesterLabs[idx - 1].week !== lab.week)"
          class="tester-week-divider"
        >Week {{ lab.week }}</div>
        <label
          class="tester-lab-item"
          :class="[
            testerLabSelection.includes(lab.slug) ? 'tester-lab-item--selected' : '',
            results[lab.slug] ? 'tester-lab-item--' + results[lab.slug].status : ''
          ]"
        >
          <input
            type="checkbox"
            :value="lab.slug"
            v-model="testerLabSelection"
            class="tester-lab-checkbox"
          />
          <span
            v-if="results[lab.slug]"
            class="tester-status-dot"
            :class="'tester-status-dot--' + results[lab.slug].status"
            :title="results[lab.slug].status.toUpperCase() + ' - ' + (results[lab.slug].date || '')"
          ></span>
          <span class="tester-lab-name">{{ lab.name }}</span>
          <button
            v-if="results[lab.slug]"
            type="button"
            class="tester-badge tester-badge--report"
            :class="'tester-badge--report-' + results[lab.slug].status"
            :title="'View report (' + results[lab.slug].status + ')'"
            :aria-label="'View test report for ' + lab.name + ' (' + results[lab.slug].status + ')'"
            @click.stop="report(lab.slug)"
          >Report</button>
          <span v-if="lab.has_test_steps" class="tester-badge tester-badge--test" title="Has test steps">T</span>
          <span v-if="lab.has_flag" class="tester-badge tester-badge--flag" title="Has flag hash">F</span>
          <span class="tester-lab-track">{{ lab.track }}</span>
        </label>
      </template>
      <div v-if="!searchedTesterLabs.length" class="tester-lab-empty">
        No labs match your filters
      </div>
    </div>
  </div>

  <div class="tester-actions">
    <button @click="runSelected" class="btn btn--primary btn--sm" :disabled="running || testerLabSelection.length === 0">
      {{ running ? 'Testing...' : 'Run Selected' }}
    </button>
    <button v-if="running" @click="cancel" class="btn btn--danger btn--sm" :disabled="cancelling">
      {{ cancelling ? 'Cancelling...' : 'Cancel' }}
    </button>
    <button @click="testerLabSelection = searchedTesterLabs.map(l => l.slug)" class="btn btn--secondary btn--sm" :disabled="running">
      Select All
    </button>
    <button @click="testerLabSelection = []" class="btn btn--secondary btn--sm" :disabled="running">
      Deselect
    </button>
    <button @click="clearResults" class="btn btn--secondary btn--sm" :disabled="running">
      Clear Output
    </button>
  </div>
</div>

<!-- Terminal -->
<div class="diagnostics-terminal">
  <div class="diagnostics-terminal-header">
    <span class="diagnostics-terminal-dot" :class="{ 'diagnostics-terminal-dot--active': running }"></span>
    <span class="diagnostics-terminal-label">ocr-exercise-tester</span>
    <template v-if="running && progress.total > 0">
      <span class="tester-progress-text">{{ progress.current }}/{{ progress.total }}</span>
      <div class="tester-progress-bar">
        <div class="tester-progress-fill" :style="{ width: progress.pct + '%' }"></div>
      </div>
      <span class="tester-progress-pct">{{ progress.pct }}%</span>
    </template>
  </div>
  <div class="diagnostics-terminal-body" ref="testerTerminalRef" style="max-height: 600px;">
    <div v-if="!sections.length && !running" class="diagnostics-empty">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
        <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
      </svg>
      <p>Select labs and click <strong>Run Tests</strong> to validate exercises end-to-end.</p>
    </div>

    <template v-for="(section, sIdx) in sections" :key="section.test_key">
      <div class="diagnostics-section-header">-- {{ section.name }} --</div>
      <div v-for="(line, lIdx) in section.lines" :key="sIdx + '-' + lIdx" class="diagnostics-line">
        <span class="diagnostics-line-time">{{ line.timestamp }}</span>
        <span class="diagnostics-line-level" :class="'diagnostics-level--' + line.level">
          [{{ line.level === 'ok' ? 'PASS' : line.level === 'error' ? 'FAIL' : line.level === 'warning' ? 'WARN' : 'INFO' }}]
        </span>
        <span class="diagnostics-line-msg">{{ line.message }}</span>
      </div>
    </template>

    <div v-if="running" class="diagnostics-cursor">_</div>
  </div>
</div>
</template>

<script setup>
// System → Exercise Tester. The run itself (state, sections, progress, results,
// polling) lives in useExerciseTester because the Exercises tab's inline
// quick-test row shows the same run. This component owns what is panel-only:
// the lab catalogue, the filters, and the selection.
import { computed, onMounted, onUnmounted, ref } from 'vue'

import api from '../api/axios'
import { useExerciseTester } from '../composables/useExerciseTester'

const {
  running,
  cancelling,
  sections,
  results,
  progress,
  summary,
  setLabs,
  registerTerminal,
  unregisterTerminal,
  fetchResults,
  clearResults,
  startRun,
  cancel,
  checkActive,
  report,
} = useExerciseTester()

const testerLabList = ref([])
const testerTracks = ref([])
const testerCategories = ref([])
const testerCourses = ref([])
const testerLabSelection = ref([])
const testerTrackFilter = ref('')
const testerCategoryFilter = ref('')
const testerCourseFilter = ref('')
const testerSearchQuery = ref('')
const testerStatusFilter = ref('')
const testerTerminalRef = ref(null)

const loadLabs = async () => {
  try {
    const { data } = await api.get('/admin/exercise-test/labs')
    testerLabList.value = data
    setLabs(data)
    const tracks = new Set(data.map((l) => l.track).filter(Boolean))
    testerTracks.value = [...tracks].sort()
    const cats = new Set(data.map((l) => l.category).filter(Boolean))
    testerCategories.value = [...cats].sort()
    const courseMap = {}
    for (const lab of data) {
      for (const c of (lab.courses || [])) {
        courseMap[c.id] = c
      }
    }
    testerCourses.value = Object.values(courseMap).sort((a, b) => a.name.localeCompare(b.name))
  } catch { /* the tester route is optional */ }
}

const filteredTesterLabs = computed(() => {
  let labs = testerLabList.value
  if (testerTrackFilter.value) labs = labs.filter((l) => l.track === testerTrackFilter.value)
  if (testerCategoryFilter.value) labs = labs.filter((l) => l.category === testerCategoryFilter.value)
  if (testerCourseFilter.value) {
    const cid = Number(testerCourseFilter.value)
    labs = labs.filter((l) => l.courses && l.courses.some((c) => c.id === cid))
  }
  return labs
})

const searchedTesterLabs = computed(() => {
  let labs = filteredTesterLabs.value
  const sf = testerStatusFilter.value
  if (sf === 'ok') labs = labs.filter((l) => results.value[l.slug]?.status === 'ok')
  else if (sf === 'warning') labs = labs.filter((l) => results.value[l.slug]?.status === 'warning')
  else if (sf === 'failed') labs = labs.filter((l) => results.value[l.slug]?.status === 'error' || results.value[l.slug]?.status === 'cancelled')
  else if (sf === 'untested') labs = labs.filter((l) => !results.value[l.slug])
  const q = testerSearchQuery.value.toLowerCase().trim()
  if (q) labs = labs.filter((l) => l.name.toLowerCase().includes(q) || l.slug.toLowerCase().includes(q))
  // Sort by week when a course filter is active
  if (testerCourseFilter.value) {
    labs = [...labs].sort((a, b) => (a.week ?? 999) - (b.week ?? 999))
  }
  return labs
})

const runSelected = () => {
  startRun(testerLabSelection.value)
}

onMounted(() => {
  registerTerminal(testerTerminalRef)
  loadLabs()
  fetchResults()
  checkActive()
})

onUnmounted(() => {
  unregisterTerminal(testerTerminalRef)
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

.tester-controls {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.tester-filters {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.tester-filter-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.tester-track-select,
.tester-category-select,
.tester-status-select {
  width: 160px;
  flex-shrink: 0;
}

.tester-search {
  flex: 1;
  max-width: 300px;
  padding: 0.5rem 0.75rem !important;
  font-size: 0.8125rem !important;
}

.tester-selection-count {
  font-size: 0.75rem;
  color: var(--text-muted);
  white-space: nowrap;
  margin-left: 0.25rem;
}

/* Results summary bar */
.tester-results-summary {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem 0.75rem;
  margin-bottom: 0.375rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 0.75rem;
  color: var(--text-secondary);
}
.tester-summary-item {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-weight: 500;
}
.tester-summary-item--ok { color: var(--success); }
.tester-summary-item--warning { color: var(--warning); }
.tester-summary-item--error { color: var(--danger); }
.tester-summary-item--total {
  margin-left: auto;
  color: var(--text-muted);
  font-weight: 400;
}

.tester-lab-picker {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
}

.tester-lab-picker::-webkit-scrollbar {
  width: 6px;
}
.tester-lab-picker::-webkit-scrollbar-track {
  background: var(--bg-primary);
}
.tester-lab-picker::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.tester-week-divider {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.625rem;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent-blue, #60a5fa);
  background: rgba(96, 165, 250, 0.08);
  border-bottom: 1px solid rgba(96, 165, 250, 0.2);
}

.tester-week-divider::before,
.tester-week-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: rgba(96, 165, 250, 0.25);
}

.tester-course-select {
  min-width: 160px;
}

.tester-lab-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.625rem;
  cursor: pointer;
  font-size: 0.8125rem;
  color: var(--text-secondary);
  border-bottom: 1px solid rgba(51, 65, 85, 0.4);
  transition: background 0.15s ease;
}

.tester-lab-item:last-child {
  border-bottom: none;
}

.tester-lab-item:hover {
  background: var(--hover-bg);
}

.tester-lab-item--selected {
  background: rgba(59, 130, 246, 0.08);
  color: var(--text-primary);
}

.tester-lab-item--ok {
  border-left: 3px solid #22c55e;
}
.tester-lab-item--warning {
  border-left: 3px solid #f59e0b;
}
.tester-lab-item--error {
  border-left: 3px solid #ef4444;
}
.tester-lab-item--cancelled {
  border-left: 3px solid #6b7280;
}

.tester-lab-checkbox {
  accent-color: var(--accent);
  flex-shrink: 0;
  width: 14px;
  height: 14px;
}

/* Status dot indicator */
.tester-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.tester-status-dot--ok {
  background: var(--success);
  box-shadow: 0 0 4px rgba(34, 197, 94, 0.5);
}
.tester-status-dot--warning {
  background: var(--warning);
  box-shadow: 0 0 4px rgba(245, 158, 11, 0.5);
}
.tester-status-dot--error {
  background: var(--danger);
  box-shadow: 0 0 4px rgba(239, 68, 68, 0.5);
}
.tester-status-dot--cancelled {
  background: var(--text-muted);
  box-shadow: 0 0 4px rgba(107, 114, 128, 0.3);
}

.tester-lab-name {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tester-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: inherit;
  line-height: 1;
  width: 18px;
  height: 18px;
  border-radius: 3px;
  font-size: 0.625rem;
  font-weight: 700;
  flex-shrink: 0;
}

.tester-badge--test {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.tester-badge--flag {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.tester-badge--report {
  width: auto;
  padding: 0 0.375rem;
  cursor: pointer;
  transition: background 0.15s ease, border-color 0.15s ease;
  background: rgba(100, 116, 139, 0.15);
  color: var(--text-secondary);
  border: 1px solid rgba(100, 116, 139, 0.3);
}
.tester-badge--report:hover {
  filter: brightness(1.2);
}
.tester-badge--report-ok {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border-color: rgba(34, 197, 94, 0.4);
}
.tester-badge--report-ok:hover {
  background: rgba(34, 197, 94, 0.25);
}
.tester-badge--report-warning {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
  border-color: rgba(245, 158, 11, 0.4);
}
.tester-badge--report-warning:hover {
  background: rgba(245, 158, 11, 0.25);
}
.tester-badge--report-error {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
  border-color: rgba(239, 68, 68, 0.4);
}
.tester-badge--report-error:hover {
  background: rgba(239, 68, 68, 0.25);
}
.tester-badge--report-cancelled {
  background: rgba(107, 114, 128, 0.15);
  color: #9ca3af;
  border-color: rgba(107, 114, 128, 0.4);
}

.tester-lab-track {
  font-size: 0.6875rem;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 0.125rem 0.375rem;
  border-radius: 3px;
  flex-shrink: 0;
  text-transform: capitalize;
}

.tester-lab-empty {
  padding: 1.5rem;
  text-align: center;
  color: var(--text-muted);
  font-size: 0.8125rem;
}

.tester-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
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

.diagnostics-section-header {
  color: var(--accent-text);
  padding: 0.5rem 0 0.25rem 0;
  font-weight: 600;
  letter-spacing: 0.5px;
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
