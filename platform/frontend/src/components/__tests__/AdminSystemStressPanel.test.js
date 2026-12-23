import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemStressPanel from '../AdminSystemStressPanel.vue'

const get = vi.fn()
const post = vi.fn()
const requireExportReason = vi.fn()
const downloadBlob = vi.fn()
const { confirmAction } = vi.hoisted(() => ({ confirmAction: vi.fn() }))

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
  },
}))

vi.mock('../../composables/useConfirm', () => ({
  useConfirm: () => ({ confirm: confirmAction, prompt: vi.fn() }),
}))

vi.mock('../../utils/exportReason', () => ({
  requireExportReason: (...args) => requireExportReason(...args),
}))

vi.mock('../../utils/download', () => ({
  downloadBlob: (...args) => downloadBlob(...args),
}))

const results = {
  endpoints: [
    { endpoint: '/api/labs', calls: 120, p50: 0.02, p95: 0.4, p99: 0.9, errors: 0, passed: true },
  ],
  total_calls: 120,
  total_errors: 0,
  error_rate: 0,
  error_rate_passed: true,
  all_thresholds_passed: true,
  duration_seconds: 42,
  level: 1,
}

function mockApi({ active = { run_id: null }, last = { results: null }, events } = {}) {
  get.mockImplementation((url) => {
    if (url === '/admin/stress-test/active') return Promise.resolve({ data: active })
    if (url === '/admin/stress-test/last-result') return Promise.resolve({ data: last })
    if (url.startsWith('/admin/stress-test/events/')) return events ? events() : Promise.resolve({ data: { events: [], status: 'complete', event_count: 0 } })
    return Promise.resolve({ data: {} })
  })
  post.mockResolvedValue({ data: { messages: [] } })
}

async function mountPanel() {
  const wrapper = mount(AdminSystemStressPanel)
  await vi.waitFor(() => expect(get).toHaveBeenCalledWith('/admin/stress-test/active'))
  return wrapper
}

describe('AdminSystemStressPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    requireExportReason.mockReset()
    downloadBlob.mockReset()
    confirmAction.mockReset()
    vi.unstubAllGlobals()
    mockApi()
  })

  it('restores the last completed run on mount', async () => {
    mockApi({ last: { results, level: 3, users: 60 } })
    const wrapper = await mountPanel()

    await vi.waitFor(() => expect(wrapper.find('.data-table').exists()).toBe(true))
    expect(wrapper.text()).toContain('/api/labs')
    expect(wrapper.text()).toContain('42s')
    // level 3 restores the warning banner too
    expect(wrapper.text()).toContain('Level 3 pre-spawns Docker containers')
    expect(wrapper.find('select').element.value).toBe('3')
  })

  it('reattaches to a run that is already active', async () => {
    mockApi({
      active: { run_id: 'run-2', status: 'running', users: 5 },
      events: () => Promise.resolve({ data: { events: [], status: 'complete', event_count: 0, results } }),
    })
    const wrapper = await mountPanel()

    await vi.waitFor(() =>
      expect(get).toHaveBeenCalledWith('/admin/stress-test/events/run-2', { params: { after: 0 } })
    )
    expect(post).not.toHaveBeenCalled()
  })

  it('runs a test, streams its lines, and shows the finished results', async () => {
    mockApi({
      events: () => Promise.resolve({
        data: {
          events: [
            { type: 'line', timestamp: '00:01', level: 'ok', message: 'spawned 10 users' },
            { type: 'progress', completed: 10, total: 10 },
            { type: 'complete', results },
          ],
          status: 'complete',
          event_count: 3,
          results,
        },
      }),
    })
    post.mockResolvedValue({ data: { run_id: 'run-1', users: 10 } })
    const wrapper = await mountPanel()

    await wrapper.findAll('button').find((b) => b.text() === 'Run Test').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/stress-test', {
      level: 1,
      users: 45,
      concurrent_spawns: 5,
    }))
    await vi.waitFor(() => expect(wrapper.text()).toContain('spawned 10 users'))
    await vi.waitFor(() => expect(wrapper.find('.data-table').exists()).toBe(true))
    expect(wrapper.text()).toContain('PASS')
  })

  it('cancels the run that is in progress', async () => {
    mockApi({
      // Never resolves: the run stays live while the test clicks Cancel.
      events: () => new Promise(() => {}),
    })
    post.mockResolvedValue({ data: { run_id: 'run-9', users: 4 } })
    const wrapper = await mountPanel()

    await wrapper.findAll('button').find((b) => b.text() === 'Run Test').trigger('click')
    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/stress-test', {
      level: 1,
      users: 45,
      concurrent_spawns: 5,
    }))
    await vi.waitFor(() => expect(wrapper.findAll('button').some((b) => b.text() === 'Cancel')).toBe(true))

    await wrapper.findAll('button').find((b) => b.text() === 'Cancel').trigger('click')

    await vi.waitFor(() =>
      expect(post).toHaveBeenCalledWith('/admin/stress-test/cancel', { run_id: 'run-9' })
    )
    expect(wrapper.emitted('notify').some(([message]) => message === 'Cancelling stress test...')).toBe(true)
  })

  it('puts a clearance reason on the PDF export and reports failures', async () => {
    mockApi({ last: { results } })
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('.data-table').exists()).toBe(true))

    requireExportReason.mockReturnValueOnce('')
    await wrapper.findAll('button').find((b) => b.text() === 'PDF Report').trigger('click')
    expect(post).not.toHaveBeenCalled()

    requireExportReason.mockReturnValueOnce('pilot load test')
    post.mockResolvedValueOnce({ data: new Blob(['pdf']) })
    await wrapper.findAll('button').find((b) => b.text() === 'PDF Report').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith(
      '/admin/stress-test/report',
      expect.objectContaining({ endpoints: expect.any(Array) }),
      { params: { reason: 'pilot load test' }, responseType: 'blob' }
    ))
    expect(downloadBlob).toHaveBeenCalledTimes(1)
  })

  it('cleans up only after confirmation and surfaces the messages', async () => {
    confirmAction.mockResolvedValueOnce(false)
    const wrapper = await mountPanel()

    const cleanup = () => wrapper.findAll('button').find((b) => b.text() === 'Cleanup')
    await cleanup().trigger('click')
    expect(post).not.toHaveBeenCalled()

    confirmAction.mockResolvedValueOnce(true)
    post.mockResolvedValueOnce({ data: { messages: ['removed 45 users', 'removed 2 labs'] } })
    await cleanup().trigger('click')

    await vi.waitFor(() =>
      expect(wrapper.emitted('notify').some(([message]) => message === 'removed 45 users; removed 2 labs')).toBe(true)
    )
  })

  it('shows the level 4 warning when that level is selected', async () => {
    const wrapper = await mountPanel()

    await wrapper.find('select').setValue(4)

    expect(wrapper.text()).toContain('Level 4 spawns standalone RangeBoxes')
    expect(wrapper.findAll('input[aria-label="Concurrent Spawns"]')).toHaveLength(1)
  })

  it('stops the poll timer when it unmounts', async () => {
    const clearTimeoutSpy = vi.spyOn(globalThis, 'clearTimeout')
    const setTimeoutSpy = vi.spyOn(globalThis, 'setTimeout').mockImplementation(() => 7)
    mockApi({
      active: { run_id: 'run-3', status: 'running', users: 2 },
      events: () => Promise.resolve({ data: { events: [], status: 'running', event_count: 0 } }),
    })

    const wrapper = mount(AdminSystemStressPanel)
    await vi.waitFor(() => expect(setTimeoutSpy).toHaveBeenCalledWith(expect.any(Function), 2000))

    wrapper.unmount()
    expect(clearTimeoutSpy).toHaveBeenCalledWith(7)

    setTimeoutSpy.mockRestore()
    clearTimeoutSpy.mockRestore()
  })
})
