import { mount } from '@vue/test-utils'
import { ref } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import AdminSystemTab from '../AdminSystemTab.vue'
import { useSystemTab } from '../../composables/useSystemTab'

const flags = { exerciseTester: true, stressTester: true }

vi.mock('../../composables/useModules', () => ({
  useModules: () => ({
    exerciseTester: ref(flags.exerciseTester),
    stressTester: ref(flags.stressTester),
  }),
}))

const stubs = {
  AdminSystemHealthPanel: { name: 'AdminSystemHealthPanel', template: '<div class="stub-health" />', emits: ['notify', 'status-loaded'] },
  AdminSystemMetricsPanel: { name: 'AdminSystemMetricsPanel', template: '<div class="stub-metrics" />' },
  AdminSystemIntegrityPanel: { name: 'AdminSystemIntegrityPanel', template: '<div class="stub-integrity" />' },
  AdminSystemBackupsPanel: { name: 'AdminSystemBackupsPanel', template: '<div class="stub-backups" />', emits: ['notify'] },
  AdminSystemSoftwarePanel: { name: 'AdminSystemSoftwarePanel', template: '<div class="stub-software" />' },
  AdminSystemTesterPanel: { name: 'AdminSystemTesterPanel', template: '<div class="stub-tester" />' },
  AdminSystemStressPanel: { name: 'AdminSystemStressPanel', template: '<div class="stub-stress" />', emits: ['notify'] },
}

function mountTab() {
  return mount(AdminSystemTab, { global: { stubs } })
}

describe('AdminSystemTab', () => {
  beforeEach(() => {
    useSystemTab().subTab.value = 'health'
    flags.exerciseTester = true
    flags.stressTester = true
  })

  it('opens on health and mounts exactly one panel', async () => {
    const wrapper = mountTab()

    expect(wrapper.find('.stub-health').exists()).toBe(true)
    expect(wrapper.findAll('[class^="stub-"]')).toHaveLength(1)
  })

  it('switches to each sub-tab and mounts only that panel', async () => {
    const wrapper = mountTab()

    for (const [label, stub] of [
      ['Metrics', 'stub-metrics'],
      ['Integrity', 'stub-integrity'],
      ['Backups', 'stub-backups'],
      ['Software', 'stub-software'],
      ['Exercise Tester', 'stub-tester'],
      ['Stress Tester', 'stub-stress'],
    ]) {
      await wrapper.findAll('button').find((b) => b.text() === label).trigger('click')
      expect(wrapper.findAll('[class^="stub-"]')).toHaveLength(1)
      expect(wrapper.find(`.${stub}`).exists()).toBe(true)
    }
  })

  it('hides the gated sub-tabs when the modules are off', async () => {
    flags.exerciseTester = false
    flags.stressTester = false
    const wrapper = mountTab()

    const labels = wrapper.findAll('button').map((b) => b.text())
    expect(labels).not.toContain('Exercise Tester')
    expect(labels).not.toContain('Stress Tester')
  })

  it('forwards a child notification to the page toast channel', async () => {
    const wrapper = mountTab()

    wrapper.findComponent({ name: 'AdminSystemHealthPanel' }).vm.$emit('notify', 'Failed to load status', 'error')

    expect(wrapper.emitted('notify')[0]).toEqual(['Failed to load status', 'error'])
  })

  it('remembers the selected sub-tab across mounts', async () => {
    const first = mountTab()
    await first.findAll('button').find((b) => b.text() === 'Backups').trigger('click')
    first.unmount()

    const second = mountTab()
    expect(second.find('.stub-backups').exists()).toBe(true)
  })
})
