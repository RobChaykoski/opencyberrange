# ADR 0012: Journey metadata is excluded from the signed lab hash

Status: **Accepted**
Date: 2026-11-29
Related: [Competency review cycle](../COMPETENCY-REVIEW-CYCLE.md),
[Connected journeys](../CONNECTED-JOURNEYS.md)

## Context

A competency contract review signs the contract the platform holds for a lab,
keyed by a hash of the lab's contract-bearing files. Adding a `journey` block to
`lab.yaml` changed that hash and staled 16 signed reviews, even though the block
records platform routing rather than anything the reviewer judged. Fourteen more
labs were about to be connected.

## Decision

The top-level `journey` block is removed before `lab.yaml` is hashed. Every
other line, and every other contract-bearing Markdown or YAML file, stays
covered. A file without the block hashes byte-for-byte as before, so no other
lab's signature moves.

## Consequences

- Connecting a lab to a campaign cannot invalidate a competency signature.
- The rule was verified against history: recomputing the hash at the
  pre-journey commits matches today for all 19 connected labs.
- Assessment content and platform wiring are now separate concepts in the digest.
  Future metadata that does not affect assessment should follow the same rule.
