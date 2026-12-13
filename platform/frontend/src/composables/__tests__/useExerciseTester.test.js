import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useExerciseTester } from '../useExerciseTester'

const get = vi.fn()
const post = vi.fn()

vi.mock('../../api/axios', () => ({
  default: {
    get: (...args) => get(...args),
    post: (...args) => post(...args),
    delete: vi.fn(),
  },
}))

vi.mock('../useModules', () => ({
  useModules: () => ({ exerciseTester: { value: true } }),
}))

vi.mock('../../utils/exportReason', () => ({ requireExportReason: vi.fn() }))
vi.mock('../../utils/download', () => ({ downloadBlob: vi.fn() }))

describe('useExerciseTester', () => {
  beforeEach(() => {
    get.mockReset()
    post.mockReset()
    useExerciseTester().reset()
  })

  it('reattaches a running single-lab run and points the quick-test row at it', async () => {
    get.mockImplementation((url) => {
      if (url === '/admin/exercise-test/active') {
        return Promise.resolve({
          data: { run_id: 'run-4', status: 'running', total_labs: 1, labs_completed: 0, lab_slugs: ['linux-2-1'] },
        })
      }
      if (url.startsWith('/admin/exercise-test/events/')) {
        return new Promise(() => {})
      }
      return Promise.resolve({ data: {} })
    })
    const tester = useExerciseTester()

    await tester.checkActive()

    expect(tester.running.value).toBe(true)
    expect(tester.runId.value).toBe('run-4')
    expect(tester.quickTestSlug.value).toBe('linux-2-1')
    expect(get).toHaveBeenCalledWith('/admin/exercise-test/events/run-4', { params: { after: 0 } })
  })

  it('starts a quick run and exposes it to the quick-test row', async () => {
    post.mockResolvedValue({ data: { run_id: 'run-5', total_labs: 1 } })
    get.mockResolvedValue({ data: { events: [], status: 'complete', event_count: 0 } })
    const tester = useExerciseTester()

    await tester.startQuickRun('web-2-2')

    expect(post).toHaveBeenCalledWith('/admin/exercise-test', { lab_slugs: ['web-2-2'] })
    expect(tester.quickTestSlug.value).toBe('web-2-2')
    expect(tester.runId.value).toBe('run-5')
  })

  it('does not start a run with an empty selection', async () => {
    const tester = useExerciseTester()

    await tester.startRun([])

    expect(post).not.toHaveBeenCalled()
  })
})
