import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemMetricsPanel from '../AdminSystemMetricsPanel.vue'

const get = vi.fn()
const post = vi.fn()
vi.mock('../../api/axios', () => ({
  default: { get: (...args) => get(...args), post: (...args) => post(...args) },
}))

const series = [
  {
    created_at: '2026-12-11T22:00:00',
    load1: 1,
    load5: 1,
    load15: 1,
    mem_used_mb: 100,
    mem_total_mb: 400,
    disk_used_gb: 10,
    disk_total_gb: 100,
    active_sessions: 2,
    db_connections: 3,
    rangebox_count: 1,
    docker_containers: 4,
    docker_images: 9,
  },
  {
    created_at: '2026-12-11T22:01:00',
    load1: 2,
    load5: 1.5,
    load15: 1,
    mem_used_mb: 200,
    mem_total_mb: 400,
    disk_used_gb: 20,
    disk_total_gb: 100,
    active_sessions: 5,
    db_connections: 6,
    rangebox_count: 2,
    docker_containers: 7,
    docker_images: 11,
  },
]

const payload = {
  cpu_count: 4,
  sample_count: 2,
  series,
  latest: { ...series[1], cpu_count: 4 },
}

async function mountPanel() {
  const wrapper = mount(AdminSystemMetricsPanel)
  await vi.waitFor(() => expect(wrapper.findAll('.metric-card')).toHaveLength(8))
  return wrapper
}

describe('AdminSystemMetricsPanel', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    get.mockResolvedValue({ data: payload })
  })

  it('fetches the default 24-hour window on mount', async () => {
    await mountPanel()

    expect(get).toHaveBeenCalledWith('/admin/system/metrics?hours=24')
  })

  it('renders one card per metric with the latest value', async () => {
    const wrapper = await mountPanel()

    const labels = wrapper.findAll('.metric-card__label').map((node) => node.text())
    expect(labels).toEqual([
      'CPU load (1m)',
      'Memory used',
      'Disk used',
      'Active lab sessions',
      'DB connections',
      'Live RangeBoxes',
      'Containers',
      'Docker images',
    ])
    expect(wrapper.findAll('.metric-card__value').map((node) => node.text())).toEqual([
      '2.00',
      '50%',
      '20%',
      '5',
      '6',
      '2',
      '7',
      '11',
    ])
    expect(wrapper.text()).toContain('2 sample(s) in this window')
    expect(wrapper.text()).toContain('Samples are kept for 30 days')
  })

  it('draws a sparkline from the selected window', async () => {
    const wrapper = await mountPanel()

    const points = wrapper.find('.metric-card__chart polyline').attributes('points')
    expect(points.split(' ')).toHaveLength(2)
    expect(points).not.toBe('0,28 240,28')
  })

  it('refetches when the window changes', async () => {
    const wrapper = await mountPanel()

    await wrapper.find('select').setValue(168)

    await vi.waitFor(() =>
      expect(get).toHaveBeenCalledWith('/admin/system/metrics?hours=168')
    )
  })

  it('takes a sample and reloads the window', async () => {
    post.mockResolvedValue({ data: { ok: true } })
    const wrapper = await mountPanel()
    const before = get.mock.calls.length

    await wrapper.findAll('button')[0].trigger('click')

    await vi.waitFor(() => expect(get.mock.calls.length).toBeGreaterThan(before))
    expect(post).toHaveBeenCalledWith('/admin/system/metrics/sample')
  })

  it('reports a load failure instead of an empty graph', async () => {
    get.mockRejectedValueOnce({ response: { data: { detail: 'Metrics unavailable' } } })
    const wrapper = mount(AdminSystemMetricsPanel)

    await vi.waitFor(() => expect(wrapper.text()).toContain('Metrics unavailable'))
    expect(wrapper.findAll('.metric-card')).toHaveLength(0)
  })

  it('starts one refresh timer on mount and stops it on unmount', async () => {
    const setIntervalSpy = vi.spyOn(globalThis, 'setInterval').mockImplementation(() => 42)
    const clearIntervalSpy = vi.spyOn(globalThis, 'clearInterval').mockImplementation(() => {})

    const wrapper = mount(AdminSystemMetricsPanel)
    expect(setIntervalSpy).toHaveBeenCalledWith(expect.any(Function), 60000)

    wrapper.unmount()
    expect(clearIntervalSpy).toHaveBeenCalledWith(42)

    setIntervalSpy.mockRestore()
    clearIntervalSpy.mockRestore()
  })
})
