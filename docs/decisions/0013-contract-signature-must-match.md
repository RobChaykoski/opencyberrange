# ADR 0013: A signature must match the server's contract

Status: **Accepted**
Date: 2026-11-29
Related: [Competency review cycle](../COMPETENCY-REVIEW-CYCLE.md),
[Design review](../DESIGN-REVIEW-2026-11-29.md)

## Context

The review form submits the contract it displayed. Production accepted a
signature for `linux-1-1-ssh-service-detection` that carried
`linux-2-1-ssh-basic-login`'s competencies. The signed snapshot therefore
attested the wrong exercise, and the lab immediately read stale against the
contract the platform serves. An audit of all 223 signed reviews found exactly
one such record.

## Decision

`save_draft` and `sign` compare the submitted competency ids and weights with
the contract the platform holds for that slug. A mismatch is refused with
`409 contract_review_contract_mismatch`, naming what was added, removed, or
reweighted, and telling the reviewer to reload the lab's page.

## Consequences

- A signature can only attest the contract the platform will serve.
- A stale client cannot silently sign another lab's content.
- The existing bad record must be superseded by re-signing from a freshly
  loaded page; there is no automatic correction of a signature.
