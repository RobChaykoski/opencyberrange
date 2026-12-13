import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemTesterPanel from '../AdminSystemTesterPanel.vue'
import { useExerciseTester } from '../../composables/useExerciseTester'

const get = vi.fn()
const post = vi.fn()
const del = vi.fn()
const requireExportReason = vi.fn()
const downloadBlob = vi.fn()

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
    delete: (...args) => del(...args),
  },
}))

vi.mock('../../composables/useModules', () => ({
  useModules: () => ({ exerciseTester: { value: true } }),
}))

vi.mock('../../utils/exportReason', () => ({
  requireExportReason: (...args) => requireExportReason(...args),
}))

vi.mock('../../utils/download', () => ({
  downloadBlob: (...args) => downloadBlob(...args),
}))

const labs = [
  { slug: 'linux-1-1', name: 'Linux Basics', track: 'linux', category: 'Fundamentals', courses: [], week: 1 },
  { slug: 'web-1-1', name: 'Web Recon', track: 'web', category: 'Web', courses: [{ id: 3, code: 'CYS-101', name: 'Intro' }], week: 2 },
  { slug: 'windows-1-1', name: 'Windows Logs', track: 'windows', category: 'Forensics', courses: [] },
]

function mockApi({ results = {}, active = { run_id: null }, events } = {}) {
  get.mockImplementation((url) => {
    if (url === '/admin/exercise-test/labs') return Promise.resolve({ data: labs })
    if (url === '/admin/exercise-test/results') return Promise.resolve({ data: results })
    if (url === '/admin/exercise-test/active') return Promise.resolve({ data: active })
    if (url.startsWith('/admin/exercise-test/events/')) {
      return events ? events() : Promise.resolve({ data: { events: [], status: 'complete', event_count: 0 } })
    }
    return Promise.resolve({ data: {} })
  })
  post.mockResolvedValue({ data: { run_id: 'run-1', total_labs: 1 } })
  del.mockResolvedValue({ data: {} })
}

async function mountPanel() {
  const wrapper = mount(AdminSystemTesterPanel)
  await vi.waitFor(() => expect(wrapper.findAll('.tester-lab-item').length).toBe(labs.length))
  return wrapper
}

describe('AdminSystemTesterPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    del.mockReset()
    requireExportReason.mockReset()
    downloadBlob.mockReset()
    useExerciseTester().reset()
    mockApi()
  })

  it('loads the catalogue and the saved results on mount', async () => {
    mockApi({ results: { 'linux-1-1': { status: 'ok', date: 'now', labName: 'Linux Basics' } } })
    const wrapper = await mountPanel()

    await vi.waitFor(() => expect(wrapper.find('.tester-results-summary').exists()).toBe(true))
    expect(wrapper.text()).toContain('1 passed')
    expect(wrapper.text()).toContain('1/3 tested')
    expect(wrapper.findAll('.tester-status-dot--ok').length).toBeGreaterThan(0)
  })

  it('filters the list by search and by track', async () => {
    const wrapper = await mountPanel()

    await wrapper.find('input[type="text"]').setValue('web')
    expect(wrapper.findAll('.tester-lab-item')).toHaveLength(1)
    expect(wrapper.text()).toContain('Web Recon')

    await wrapper.find('input[type="text"]').setValue('')
    const trackSelect = wrapper.findAll('select')[0]
    await trackSelect.setValue('windows')
    expect(wrapper.findAll('.tester-lab-item')).toHaveLength(1)
    expect(wrapper.text()).toContain('Windows Logs')
  })

  it('runs the selected labs and streams the output', async () => {
    mockApi({
      events: () => Promise.resolve({
        data: {
          events: [
            { type: 'started', run_id: 'run-7', total_labs: 1 },
            { type: 'lab_start', lab_slug: 'linux-1-1', lab_name: 'Linux Basics', lab_index: 1, total_labs: 1 },
            { type: 'section_start', test_key: 'k1', name: 'Container' },
            { type: 'line', test_key: 'k1', timestamp: '00:00', level: 'ok', message: 'container started' },
            { type: 'section_end', test_key: 'k1', status: 'ok' },
            { type: 'lab_end', lab_slug: 'linux-1-1', status: 'ok', duration_seconds: 12 },
            { type: 'complete' },
          ],
          status: 'complete',
          labs_completed: 1,
          event_count: 7,
        },
      }),
    })
    const wrapper = await mountPanel()

    await wrapper.findAll('.tester-lab-checkbox')[0].setValue(true)
    await wrapper.findAll('button').find((b) => b.text() === 'Run Selected').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/exercise-test', { lab_slugs: ['linux-1-1'] }))
    await vi.waitFor(() => expect(wrapper.text()).toContain('container started'))
    await vi.waitFor(() => expect(wrapper.text()).toContain('Completed in 12s'))
    expect(wrapper.text()).toContain('Lab 1/1: Linux Basics')
  })

  it('shows the cancel action while a run is live and posts the run id', async () => {
    mockApi({ events: () => new Promise(() => {}) })
    post.mockResolvedValue({ data: { run_id: 'run-8', total_labs: 1 } })
    const wrapper = await mountPanel()

    await wrapper.findAll('.tester-lab-checkbox')[0].setValue(true)
    await wrapper.findAll('button').find((b) => b.text() === 'Run Selected').trigger('click')
    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/exercise-test', { lab_slugs: ['linux-1-1'] }))
    await vi.waitFor(() => expect(wrapper.findAll('button').some((b) => b.text() === 'Cancel')).toBe(true))

    await wrapper.findAll('button').find((b) => b.text() === 'Cancel').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/exercise-test/cancel', { run_id: 'run-8' }))
  })

  it('asks for a reason before downloading a report', async () => {
    mockApi({ results: { 'linux-1-1': { status: 'ok', date: 'now', labName: 'Linux Basics' } } })
    const wrapper = await mountPanel()

    await vi.waitFor(() => expect(wrapper.find('.tester-badge--report').exists()).toBe(true))

    requireExportReason.mockReturnValueOnce('')
    await wrapper.find('.tester-badge--report').trigger('click')
    expect(post).not.toHaveBeenCalled()

    requireExportReason.mockReturnValueOnce('pilot evidence')
    post.mockResolvedValueOnce({ data: new Blob(['pdf']) })
    await wrapper.find('.tester-badge--report').trigger('click')

    await vi.waitFor(() => expect(downloadBlob).toHaveBeenCalledTimes(1))
    expect(post).toHaveBeenCalledWith(
      '/admin/exercise-test/report',
      expect.objectContaining({ labName: 'Linux Basics' }),
      { params: { reason: 'pilot evidence' }, responseType: 'blob' }
    )
  })

  it('clears the output through the API', async () => {
    const wrapper = await mountPanel()

    await wrapper.findAll('button').find((b) => b.text() === 'Clear Output').trigger('click')

    await vi.waitFor(() => expect(del).toHaveBeenCalledWith('/admin/exercise-test/results'))
    expect(wrapper.find('.tester-results-summary').exists()).toBe(false)
  })
})
