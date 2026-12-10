import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { describe, expect, it } from 'vitest'
import { defineComponent } from 'vue'

import AppErrorBoundary from '../AppErrorBoundary.vue'

function makeRouter() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: '/:pathMatch(.*)*', component: { template: '<div />' } }],
  })
  return router
}

describe('AppErrorBoundary', () => {
  it('shows the recovery panel when a child throws', async () => {
    const Boom = defineComponent({
      name: 'Boom',
      setup() {
        throw new Error('render exploded')
      },
      template: '<div>never</div>',
    })
    const router = makeRouter()
    const wrapper = mount(AppErrorBoundary, {
      slots: { default: Boom },
      global: { plugins: [router] },
    })
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Something went wrong')
    expect(wrapper.text()).toContain('render exploded')
    expect(wrapper.text()).toContain('Reload page')
    expect(wrapper.text()).toContain('Back to dashboard')
  })

  it('renders its slot when nothing fails', () => {
    const router = makeRouter()
    const wrapper = mount(AppErrorBoundary, {
      slots: { default: '<p>healthy page</p>' },
      global: { plugins: [router] },
    })
    expect(wrapper.text()).toContain('healthy page')
  })
})
