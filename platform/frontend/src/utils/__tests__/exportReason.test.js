import { beforeEach, describe, expect, it, vi } from 'vitest'

const { promptAction } = vi.hoisted(() => ({ promptAction: vi.fn() }))
vi.mock('../../composables/useConfirm', () => ({
  promptAction: (...args) => promptAction(...args),
}))

import { requireExportReason } from '../exportReason'

describe('requireExportReason', () => {
  beforeEach(() => promptAction.mockReset())

  it('opens a labelled prompt with the requested minimum length', async () => {
    promptAction.mockResolvedValue('  incident review  ')

    await expect(requireExportReason('Why export this report?', 5)).resolves.toBe('incident review')
    expect(promptAction).toHaveBeenCalledWith(expect.objectContaining({
      title: 'Export reason required',
      textLabel: 'Reason for export',
      message: expect.stringContaining('Why export this report?'),
      minLength: 5,
    }))
  })

  it('returns null when cancelled or too short', async () => {
    promptAction.mockResolvedValueOnce(null)
    await expect(requireExportReason()).resolves.toBeNull()

    promptAction.mockResolvedValueOnce('  x  ')
    await expect(requireExportReason()).resolves.toBeNull()
  })
})
