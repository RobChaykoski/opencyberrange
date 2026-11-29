/**
 * The review form signs the contract the platform serves for a lab.
 *
 * A draft may exist from an earlier visit, and a draft can carry stale or even
 * wrong competency content (this happened for linux-1-1, where a draft held
 * linux-2-1's competencies). Drafts therefore seed editorial fields such as the
 * rationale, never the signed competency set.
 */
export function contractForReview(detail) {
  return detail?.contract || {}
}

export function draftForEditorial(detail) {
  return detail?.draft || null
}
