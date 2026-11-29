# ADR 0015: Clean room runs locally first

Status: **Accepted**
Date: 2026-11-29
Related: [Clean room](../CLEAN-ROOM.md),
[Evidence retention](../RELEASE-6.5-EVIDENCE-RETENTION.md)

## Context

Research requests promised a clean room, but no runtime existed. Building a
container-isolated enclave first would have delayed every approval flow behind an
infrastructure project, and a shared "research" table with filters would have
been a clean room in name only.

## Decision

A clean-room session is request-scoped and local by default: the approved fields
are projected into a `0600` file under `CLEANROOM_ROOT`, deleted on close or
expiry, with unavailable fields and excluded learners reported. Sharing to an
external enclave is a separate, explicit action, HMAC-signed, and refuses when no
enclave is configured. Container isolation is deferred to 6.6.1.

## Consequences

- The approval and projection rules are implemented and testable now.
- The doc says exactly what is not isolated, so nobody mistakes the local file
  for a hardened enclave.
- The external path cannot silently broaden the dataset; it sends the same file.
- 6.6.1 changes the runtime, not the contract.
