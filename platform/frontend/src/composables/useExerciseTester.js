import { computed, nextTick, ref } from 'vue'

import api from '../api/axios'
import { downloadBlob } from '../utils/download'
import { requireExportReason } from '../utils/exportReason'
import { useModules } from './useModules'

// The exercise tester is one run with two views: the System → Exercise Tester
// panel and the inline quick-test row on the Exercises tab. Both render the same
// sections, progress, and results, so the state lives here once. The views own
// their own layout (selection, filters, terminal element) and register their
// terminal so the stream scrolls whichever one is on screen.
const running = ref(false)
const cancelling = ref(false)
const sections = ref([])
const complete = ref(null)
const results = ref({})
const runId = ref(null)
const progressCurrent = ref(0)
const progressTotal = ref(0)
const progressStarted = ref(0)
const labDurations = ref([])
// Which lab the inline quick-test row is showing. Set when a single-lab run
// starts or is reattached after a reload, which is the only thing that decides
// whether the Exercises tab shows a test panel.
const quickTestSlug = ref(null)

const terminals = new Set()
let pollTimer = null
let notifier = (message) => console.error(message)

const progress = computed(() => {
  const current = progressCurrent.value
  const total = progressTotal.value
  if (!total) return { current: 0, total: 0, pct: 0 }
  const pct = Math.round((current / total) * 100)
  return { current, total, pct }
})

const summary = computed(() => {
  const all = Object.values(results.value)
  return {
    passed: all.filter((r) => r.status === 'ok').length,
    warned: all.filter((r) => r.status === 'warning').length,
    failed: all.filter((r) => r.status === 'error' || r.status === 'cancelled').length,
    total: all.length,
  }
})

function setNotifier(fn) {
  notifier = typeof fn === 'function' ? fn : notifier
}

function registerTerminal(refObj) {
  if (refObj) terminals.add(refObj)
}

function unregisterTerminal(refObj) {
  terminals.delete(refObj)
}

function scrollTerminals() {
  nextTick(() => {
    for (const term of terminals) {
      if (term.value) term.value.scrollTop = term.value.scrollHeight
    }
  })
}

async function fetchResults() {
  // Editions without the exercise tester do not ship these routes, so calling
  // them 404s on every visit and leaves the panel dead. The backend already
  // reports availability; ask it instead of guessing.
  const { exerciseTester } = useModules()
  if (!exerciseTester.value) return
  try {
    const { data } = await api.get('/admin/exercise-test/results')
    // Always apply DB results so status badges stay current after re-tests
    results.value = { ...results.value, ...data }
  } catch { /* optional route on older backends */ }
}

async function clearResults() {
  const { exerciseTester } = useModules()
  sections.value = []
  complete.value = null
  results.value = {}
  if (!exerciseTester.value) return
  try { await api.delete('/admin/exercise-test/results') } catch { /* best effort */ }
}

function processEvents(events, ctx) {
  for (const event of events) {
    if (event.type === 'started' && event.run_id) {
      runId.value = event.run_id
      progressTotal.value = event.total_labs || 0
      if (!progressStarted.value) progressStarted.value = Date.now()
    } else if (event.type === 'lab_start') {
      ctx.currentLabSlug = event.lab_slug
      ctx.currentLabName = event.lab_name
      ctx.labSections[ctx.currentLabSlug] = []
      const sep = { name: `Lab ${event.lab_index}/${event.total_labs}: ${event.lab_name}`, test_key: `_lab_${event.lab_slug}`, status: 'running', lines: [] }
      ctx.sectionMap[sep.test_key] = sep
      sections.value.push(sep)
    } else if (event.type === 'section_start') {
      const section = { name: event.name, test_key: event.test_key, status: 'running', lines: [] }
      ctx.sectionMap[event.test_key] = section
      sections.value.push(section)
      if (ctx.currentLabSlug && ctx.labSections[ctx.currentLabSlug]) {
        ctx.labSections[ctx.currentLabSlug].push(section)
      }
    } else if (event.type === 'line') {
      const sec = ctx.sectionMap[event.test_key]
      if (sec) {
        sec.lines.push({ timestamp: event.timestamp, level: event.level, message: event.message })
        sections.value = [...sections.value]
      }
    } else if (event.type === 'section_end') {
      const sec = ctx.sectionMap[event.test_key]
      if (sec) sec.status = event.status
      sections.value = [...sections.value]
    } else if (event.type === 'lab_end') {
      progressCurrent.value++
      labDurations.value.push(event.duration_seconds || 0)
      const sep = ctx.sectionMap[`_lab_${event.lab_slug}`]
      if (sep) {
        sep.status = event.status
        sep.lines.push({ timestamp: '', level: event.status === 'ok' ? 'ok' : 'error', message: `Completed in ${event.duration_seconds}s -- ${event.status.toUpperCase()}` })
        sections.value = [...sections.value]
      }
      const labInfo = labs.value.find((l) => l.slug === event.lab_slug)
      results.value = {
        ...results.value,
        [event.lab_slug]: {
          status: event.status,
          date: new Date().toLocaleString(),
          labName: ctx.currentLabName || event.lab_slug,
          category: labInfo?.category || '',
          duration: event.duration_seconds,
          sections: JSON.parse(JSON.stringify(ctx.labSections[event.lab_slug] || [])),
        },
      }
    } else if (event.type === 'complete') {
      complete.value = event
    }
  }
  scrollTerminals()
}

// The lab catalogue is shared for the small lookup `processEvents` does (the
// category name for a finished lab). The panel owns loading it.
const labs = ref([])

function setLabs(list) {
  labs.value = list || []
}

function startPolling(id) {
  if (pollTimer) { clearTimeout(pollTimer); pollTimer = null }
  let afterIdx = 0
  const ctx = { sectionMap: {}, labSections: {}, currentLabSlug: null, currentLabName: null }

  const poll = async () => {
    try {
      const res = await api.get(`/admin/exercise-test/events/${id}`, { params: { after: afterIdx } })
      const { events, status, labs_completed, event_count } = res.data
      progressCurrent.value = labs_completed
      if (events && events.length) {
        processEvents(events, ctx)
      }
      afterIdx = event_count
      if (status !== 'running') {
        running.value = false
        cancelling.value = false
        pollTimer = null
        await fetchResults()
        return
      }
    } catch (e) {
      console.error('Test poll error:', e)
    }
    pollTimer = setTimeout(poll, 2000)
  }
  poll()
}

function resetRun() {
  running.value = true
  cancelling.value = false
  runId.value = null
  sections.value = []
  complete.value = null
  progressCurrent.value = 0
  progressTotal.value = 0
  progressStarted.value = Date.now()
  labDurations.value = []
}

function stopPolling() {
  if (pollTimer) {
    clearTimeout(pollTimer)
    pollTimer = null
  }
}

// Stop the client poll and drop the in-flight view. The backend run is not
// cancelled; the next mount reattaches through checkActive().
function reset() {
  stopPolling()
  running.value = false
  cancelling.value = false
  sections.value = []
  complete.value = null
  runId.value = null
  progressCurrent.value = 0
  progressTotal.value = 0
  progressStarted.value = 0
  labDurations.value = []
  quickTestSlug.value = null
}

async function startRun(slugs) {
  const list = [...(slugs || [])]
  if (!list.length) return
  resetRun()
  try {
    const res = await api.post('/admin/exercise-test', { lab_slugs: list })
    const { run_id, total_labs } = res.data
    runId.value = run_id
    progressTotal.value = total_labs
    startPolling(run_id)
  } catch (e) {
    notifier(`Exercise tester failed: ${e.response?.data?.detail || e.message}`, 'error')
    running.value = false
  }
}

async function startQuickRun(labSlug) {
  quickTestSlug.value = labSlug
  await startRun([labSlug])
}

async function cancel() {
  cancelling.value = true
  if (runId.value) {
    try {
      await api.post('/admin/exercise-test/cancel', { run_id: runId.value })
    } catch (e) {
      console.error('Cancel request failed', e)
    }
  }
  // Polling will detect status change and stop automatically.
  // Fetch persisted results after a short delay for reports.
  setTimeout(async () => {
    await fetchResults()
  }, 3000)
}

async function checkActive() {
  const { exerciseTester } = useModules()
  if (!exerciseTester.value) return
  try {
    const res = await api.get('/admin/exercise-test/active')
    if (res.data.run_id && res.data.status === 'running') {
      running.value = true
      runId.value = res.data.run_id
      progressTotal.value = res.data.total_labs
      progressCurrent.value = res.data.labs_completed
      progressStarted.value = Date.now()
      sections.value = []
      complete.value = null
      labDurations.value = []
      // Restore inline quick-test panel for single-lab runs
      const slugs = res.data.lab_slugs || []
      if (slugs.length === 1 && !quickTestSlug.value) {
        quickTestSlug.value = slugs[0]
      }
      startPolling(res.data.run_id)
    }
  } catch { /* optional route on older backends */ }
}

async function report(slug) {
  const result = results.value[slug]
  if (!result) return
  const reason = await requireExportReason('Why are you exporting this exercise test report?')
  if (!reason) return
  try {
    const res = await api.post('/admin/exercise-test/report', result, {
      params: { reason },
      responseType: 'blob',
    })
    const safeName = result.labName.replace(/[^a-zA-Z0-9_-]/g, '_').toLowerCase()
    downloadBlob(new Blob([res.data], { type: 'application/pdf' }), `exercise_test_${safeName}.pdf`)
  } catch (e) {
    console.error('Failed to download exercise test report', e)
    notifier('Failed to generate report PDF', 'error')
  }
}

export function useExerciseTester() {
  return {
    running,
    cancelling,
    sections,
    complete,
    results,
    runId,
    progress,
    progressCurrent,
    progressTotal,
    progressStarted,
    labDurations,
    quickTestSlug,
    summary,
    setNotifier,
    registerTerminal,
    unregisterTerminal,
    setLabs,
    fetchResults,
    clearResults,
    startRun,
    startQuickRun,
    cancel,
    checkActive,
    report,
    stopPolling,
    reset,
  }
}
