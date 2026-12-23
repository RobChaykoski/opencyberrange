import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemBackupsPanel from '../AdminSystemBackupsPanel.vue'

const get = vi.fn()
const post = vi.fn()
const del = vi.fn()
const downloadBlob = vi.fn()
const { confirmAction, promptAction } = vi.hoisted(() => ({
  confirmAction: vi.fn(),
  promptAction: vi.fn(),
}))

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
    delete: (...args) => del(...args),
  },
}))

vi.mock('../../composables/useConfirm', () => ({
  useConfirm: () => ({ confirm: confirmAction, prompt: promptAction }),
}))

vi.mock('../../utils/download', () => ({
  downloadBlob: (...args) => downloadBlob(...args),
}))

const dayKey = (offsetDays = -1) => {
  const d = new Date()
  d.setDate(d.getDate() + offsetDays)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const recently = (offsetDays) => new Date(Date.now() - offsetDays * 86400000).toISOString()

const backups = [
  { filename: 'ocr-20261212.sql', size_bytes: 4 * 1024 * 1024, created: recently(0) },
  { filename: 'ocr-20261211.sql', size_bytes: 1536 * 1024, created: recently(1) },
]

const lastActivity = recently(1)

const calendar = {
  days: {
    [dayKey(-1)]: {
      backups: 1,
      changes: 4,
      last_backup_ts: lastActivity,
      last_change_ts: lastActivity,
    },
  },
}

function mockApi() {
  get.mockImplementation((url) => {
    if (url === '/admin/system/backups') return Promise.resolve({ data: { backups } })
    if (url === '/admin/system/activity-calendar') return Promise.resolve({ data: calendar })
    return Promise.resolve({ data: {} })
  })
  post.mockResolvedValue({ data: { message: 'Snapshot created' } })
  del.mockResolvedValue({ data: { ok: true } })
}

async function mountPanel() {
  const wrapper = mount(AdminSystemBackupsPanel)
  await vi.waitFor(() => expect(wrapper.find('table').exists()).toBe(true))
  return wrapper
}

describe('AdminSystemBackupsPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    del.mockReset()
    downloadBlob.mockReset()
    confirmAction.mockReset()
    promptAction.mockReset()
    vi.unstubAllGlobals()
    mockApi()
  })

  it('loads the snapshot list and the activity calendar on mount', async () => {
    const wrapper = await mountPanel()

    expect(get).toHaveBeenCalledWith('/admin/system/backups')
    expect(get).toHaveBeenCalledWith('/admin/system/activity-calendar')
    expect(wrapper.findAll('tbody tr')).toHaveLength(2)
    expect(wrapper.text()).toContain('ocr-20261212.sql')
    expect(wrapper.text()).toContain('4.0 MB')
    expect(wrapper.text()).toContain('1.5 MB')
  })

  it('reports a failed list load instead of an empty table', async () => {
    get.mockImplementation((url) => {
      if (url === '/admin/system/backups') return Promise.reject(new Error('nope'))
      return Promise.resolve({ data: calendar })
    })
    const wrapper = mount(AdminSystemBackupsPanel)

    await vi.waitFor(() => expect(wrapper.emitted('notify')).toBeTruthy())
    expect(wrapper.emitted('notify')[0]).toEqual(['Failed to load backups', 'error'])
  })

  it('creates a snapshot, reloads, and asks the shell to refresh health', async () => {
    const wrapper = await mountPanel()
    get.mockClear()

    await wrapper.find('.panel-header button').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalledWith('/admin/system/backup'))
    await vi.waitFor(() => expect(get).toHaveBeenCalledWith('/admin/system/backups'))
    expect(wrapper.emitted('notify')[0]).toEqual(['Snapshot created'])
    expect(wrapper.emitted('refresh-health')).toHaveLength(1)
  })

  it('requires a download reason of at least five characters', async () => {
    const wrapper = await mountPanel()
    promptAction.mockResolvedValue('  no  ')

    await wrapper.findAll('.backup-actions button')[0].trigger('click')

    expect(wrapper.emitted('notify')[0][1]).toBe('error')
    expect(get).not.toHaveBeenCalledWith(expect.stringContaining('/admin/system/backups/'), expect.anything())
  })

  it('downloads with the reason once it is long enough', async () => {
    const wrapper = await mountPanel()
    get.mockImplementation((url) => {
      if (url === '/admin/system/backups') return Promise.resolve({ data: { backups } })
      if (url === '/admin/system/activity-calendar') return Promise.resolve({ data: calendar })
      return Promise.resolve({ data: new Blob(['select 1']) })
    })
    promptAction.mockResolvedValue('incident review')

    await wrapper.findAll('.backup-actions button')[0].trigger('click')

    await vi.waitFor(() =>
      expect(get).toHaveBeenCalledWith('/admin/system/backups/ocr-20261212.sql', {
        params: { reason: 'incident review' },
        responseType: 'blob',
      })
    )
    expect(downloadBlob).toHaveBeenCalledTimes(1)
  })

  it('restores only after both confirmations', async () => {
    const wrapper = await mountPanel()
    confirmAction.mockResolvedValueOnce(false).mockResolvedValue(true)

    await wrapper.findAll('.backup-actions button')[1].trigger('click')
    expect(post).not.toHaveBeenCalled()

    await wrapper.findAll('.backup-actions button')[1].trigger('click')

    await vi.waitFor(() =>
      expect(post).toHaveBeenCalledWith('/admin/system/restore', { filename: 'ocr-20261212.sql' })
    )
    expect(confirmAction).toHaveBeenCalledTimes(3)
    expect(wrapper.emitted('refresh-health')).toHaveLength(1)
    expect(wrapper.find('.restore-overlay').exists()).toBe(false)
  })

  it('deletes only when confirmed', async () => {
    const wrapper = await mountPanel()
    confirmAction.mockResolvedValueOnce(false).mockResolvedValueOnce(true)

    await wrapper.findAll('.backup-actions button')[2].trigger('click')
    expect(del).not.toHaveBeenCalled()

    await wrapper.findAll('.backup-actions button')[2].trigger('click')

    await vi.waitFor(() => expect(del).toHaveBeenCalledWith('/admin/system/backups/ocr-20261212.sql'))
    expect(wrapper.emitted('notify').some(([message]) => message === 'Snapshot deleted')).toBe(true)
  })

  it('uploads a snapshot with restore_now matching the checkbox', async () => {
    const wrapper = await mountPanel()
    confirmAction.mockResolvedValue(true)

    await wrapper.find('.expand-btn').trigger('click')

    const input = wrapper.find('input[type="file"]')
    const file = new File(['select 1;'], 'other-system.sql', { type: 'application/sql' })
    Object.defineProperty(input.element, 'files', { value: [file], configurable: true })
    await input.trigger('change')
    expect(wrapper.text()).toContain('other-system.sql')

    await wrapper.find('.btn--warning').trigger('click')

    await vi.waitFor(() => expect(post).toHaveBeenCalled())
    const [url, form] = post.mock.calls[0]
    expect(url).toBe('/admin/system/restore/upload')
    expect(form).toBeInstanceOf(FormData)
    expect(form.get('restore_now')).toBe('true')
    expect(wrapper.emitted('notify').map(([message]) => message)).toContain('Snapshot created')
  })

  it('renders the year heatmap with a day per cell and the snapshot count', async () => {
    const wrapper = await mountPanel()

    expect(wrapper.text()).toContain('2 snapshots in the last year')
    expect(wrapper.findAll('.heatmap-month-labels span').length).toBeGreaterThan(10)
    expect(wrapper.findAll('.heatmap-cell').length).toBeGreaterThan(360)
    await vi.waitFor(() => expect(wrapper.find('.heatmap-cell--green').exists()).toBe(true))
  })
})
