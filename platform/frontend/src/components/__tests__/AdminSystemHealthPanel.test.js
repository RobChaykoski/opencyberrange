import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemHealthPanel from '../AdminSystemHealthPanel.vue'
import { useReleaseCheck } from '../../composables/useReleaseCheck'

const get = vi.fn()
vi.mock('../../api/axios', () => ({
  default: { get: (...args) => get(...args) },
}))

const securityMetrics = {
  mfa: { window_hours: 24, sign_ins: 40, failed: 3, failed_per_1000: 75 },
  revocation: { samples: 1200, p50_ms: 2.4, p95_ms: 7.1, max_ms: 40, unavailable: 0 },
  wiki_auth: { window_minutes: 15, subrequests: 30, per_minute: 2 },
  pool: { saturated_since_start: 0 },
}

const baseStatus = {
  overall: 'warning',
  items: [
    { name: 'Database', status: 'ok', detail: 'Connected' },
    {
      name: 'Backups',
      status: 'warning',
      detail: 'Last snapshot was 3 days ago',
      commands: ['make a snapshot'],
    },
    { name: 'Data integrity', status: 'ok', detail: 'No unattributed writes' },
  ],
}

const release = (status) => ({
  status,
  message: status === 'behind' ? 'A newer release is available.' : 'This install is current.',
  installed: '5.65.43',
  installed_normalised: '5.65.43',
  latest: '5.66.0',
  latest_normalised: '5.66.0',
  latest_tag: 'v5.66.0',
  release_url: 'https://github.com/RobChaykoski/opencyberrange/releases/tag/v5.66.0',
  upgrade: {
    summary: 'Move to the new release.',
    commands: ['bash scripts/deploy-inplace.sh --tag v5.66.0'],
    note: 'Run the dry run first.',
    rollback: 'Roll back with the previous tag.',
    runbook: 'docs/DEPLOYMENT-RUNBOOK.md',
  },
})

const identity = { mode: 'primary', node: 'ocr', hostname: 'ocr' }

function mockApi({ status = baseStatus, releasePayload = release('current'), ha } = {}) {
  get.mockImplementation((url) => {
    if (url === '/admin/system/status') return Promise.resolve({ data: status })
    if (url === '/admin/system/identity') return Promise.resolve({ data: identity })
    if (url === '/admin/system/ha') {
      return ha ? Promise.resolve({ data: ha }) : Promise.reject({ response: { data: { detail: 'HA collector offline' } } })
    }
    if (url === '/admin/system/release') return Promise.resolve({ data: releasePayload })
    if (url === '/admin/system/security-metrics') return Promise.resolve({ data: securityMetrics })
    return Promise.reject(new Error(`unexpected ${url}`))
  })
}

// The page shell owns the release fetch (banner + attention list); the panel
// renders that shared state. Prime it the way the shell would before mounting.
async function mountPanel() {
  await useReleaseCheck().fetchReleaseCheck()
  get.mockClear()
  const wrapper = mount(AdminSystemHealthPanel)
  await vi.waitFor(() => expect(wrapper.find('.security-checks-grid').exists()).toBe(true))
  return wrapper
}

describe('AdminSystemHealthPanel', () => {
  beforeEach(() => {
    get.mockReset()
    mockApi()
  })

  it('fetches status, identity, and HA on mount, and leaves the release check to the shell', async () => {
    await mountPanel()

    const urls = get.mock.calls.map(([url]) => url)
    expect(urls).toContain('/admin/system/status')
    expect(urls).toContain('/admin/system/identity')
    expect(urls).toContain('/admin/system/ha')
    expect(urls).not.toContain('/admin/system/release')
  })

  it('renders each status item with its detail and commands', async () => {
    const wrapper = await mountPanel()

    const cards = wrapper.findAll('.security-check-card')
    expect(cards).toHaveLength(3)
    expect(cards[1].classes()).toContain('security-check-card--warning')
    expect(wrapper.text()).toContain('Last snapshot was 3 days ago')
    expect(wrapper.text()).toContain('make a snapshot')
    expect(wrapper.text()).toContain('Some items need attention')
  })

  it('shows the quiet inline state when every check is green', async () => {
    mockApi({
      status: { overall: 'ok', items: [{ name: 'Database', status: 'ok', detail: 'Connected' }] },
    })
    const wrapper = await mountPanel()

    expect(wrapper.find('.health-inline').exists()).toBe(true)
    expect(wrapper.text()).toContain('All good')
    expect(wrapper.find('.security-overall').exists()).toBe(false)
  })

  it('tells the shell when the status it renders came back', async () => {
    const wrapper = await mountPanel()

    expect(wrapper.emitted('status-loaded')).toHaveLength(1)
  })

  it('hands the integrity view back to the parent', async () => {
    const wrapper = await mountPanel()

    const integrityCard = wrapper
      .findAll('.security-check-card')
      .find((card) => card.text().includes('Data integrity'))
    await integrityCard.find('.security-check-action').trigger('click')

    expect(wrapper.emitted('open-integrity')).toHaveLength(1)
  })

  it('renders the release panel and expands the upgrade path', async () => {
    mockApi({ releasePayload: release('behind') })
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.find('.release-panel--behind').exists()).toBe(true))

    expect(wrapper.text()).toContain('A newer release is available.')
    expect(wrapper.text()).toContain('Update available')
    expect(wrapper.find('.release-panel__path').exists()).toBe(false)

    await wrapper.find('.expand-btn').trigger('click')

    expect(wrapper.find('.release-panel__path').exists()).toBe(true)
    expect(wrapper.text()).toContain('bash scripts/deploy-inplace.sh --tag v5.66.0')
    expect(wrapper.find('.release-panel__links a').attributes('href')).toContain('/v5.66.0/')
  })

  it('reports a failed HA check without losing the status view', async () => {
    const wrapper = await mountPanel()
    await vi.waitFor(() => expect(wrapper.text()).toContain('HA collector offline'))

    expect(wrapper.find('.security-checks-grid').exists()).toBe(true)
  })

  it('re-exposes a refresh so the parent can re-check after a backup', async () => {
    const wrapper = await mountPanel()
    const before = get.mock.calls.filter(([url]) => url === '/admin/system/status').length

    wrapper.vm.refresh()
    await vi.waitFor(() =>
      expect(get.mock.calls.filter(([url]) => url === '/admin/system/status').length).toBe(before + 1)
    )
    expect(get.mock.calls.filter(([url]) => url === '/admin/system/ha').length).toBe(2)
  })
})
