import { describe, expect, it } from 'vitest'

import { contractForReview, draftForEditorial } from '../contractReview'

describe('contract review source', () => {
  const contract = {
    competency_ids: [
      { id: 'NET-031', weight: 0.35 },
      { id: 'LIN-008', weight: 0.35 },
      { id: 'LIN-021', weight: 0.3 },
    ],
  }

  it('signs the served contract even when a stale draft exists', () => {
    const detail = {
      contract,
      draft: {
        contract_snapshot: {
          competency_ids: [
            { id: 'LIN-005', weight: 0.4 },
            { id: 'LIN-006', weight: 0.3 },
            { id: 'LIN-011', weight: 0.2 },
            { id: 'LIN-021', weight: 0.1 },
          ],
        },
      },
    }
    expect(contractForReview(detail).competency_ids).toEqual(contract.competency_ids)
  })

  it('keeps the draft only for editorial fields', () => {
    const detail = { contract, draft: { rationale: 'Reviewed the workbook.' } }
    expect(draftForEditorial(detail)?.rationale).toBe('Reviewed the workbook.')
  })

  it('falls back to an empty contract rather than another lab', () => {
    expect(contractForReview({ draft: { contract_snapshot: { competency_ids: [] } } }))
      .toEqual({})
  })
})
