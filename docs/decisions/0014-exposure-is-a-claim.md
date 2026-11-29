# ADR 0014: Exposure is a claim, not a defect

Status: **Accepted**
Date: 2026-11-29
Related: [Topology enforcement](../PLATFORM-TOPOLOGY-ENFORCEMENT.md),
[Design review](../DESIGN-REVIEW-2026-11-29.md)

## Context

Several assessment labs declared a host as **both** directly reachable and
reachable only through an intermediate. For `linux-9-1-meridian-data-breach` the
direct exposure *is* the lesson: an unprotected MySQL service found through a
leaked backup is the breach. For the capstones and the two Linux midterms the
contradiction sits on assessment design that cannot change mid-cycle.

## Decision

- A lab whose lesson is exposure keeps a genuine `direct` edge and drops the
  contradictory `internal` claim.
- A lab whose lesson is a pivot keeps the `internal` claim and is converted with
  tier networks, a forwarded path, and rewritten steps.
- An assessment lab is not converted until the brief and the steps can change
  together; the claim stays visible in the audit meanwhile.

## Consequences

- The audit distinguishes "we cannot enforce this yet" from "the metadata was
  wrong", instead of removing claims to improve the number.
- `linux-4-3` and `linux-4-1` are enforced and verified; `linux-9-1` and
  `linux-5-5` are honestly exposed; the midterms are a scheduled revision.
- The harness is the acceptance test: denial from the student bridge, positives
  from the tier networks.
