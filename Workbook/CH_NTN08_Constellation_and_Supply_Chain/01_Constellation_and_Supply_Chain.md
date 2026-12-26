# Constellation and Supply Chain — Ground Software Update Path

**Track:** ntn | **Level:** 4 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
Reading-and-case lab (no live code execution required). Orbital Relay's ground software vendor pushes an update to the constellation. Review the update path, key custody, and approval evidence, then write a supply-chain trust assessment and a safe update policy.

## Objective
Map the ground software update path and key custody across a simulated constellation, identify the trust failure, and write the control set (signing, pinning, staged rollout, revocation).

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /update/rings` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Draw the update path: vendor build → signing → ground ingest → constellation ring deployment.
2. Compare key custody records with the stated policy; find the unsigned/self-signed update that reached a ring.
3. Identify which control failed at which boundary (build provenance, signature verification, approval gate).
4. Write a safe-update policy: signing, digest pinning, staged rings, rollback, key rotation, incident notification.

## Hints
- (10m) Start from the approval log timestamp order
- (30m) A valid certificate is not the same as a trusted signer — check the key fingerprint against custody records
- (55m) The first ring accepted a manifest digest that appears in no signed release record.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, classification decision, artifact.

Answer these report questions:
- which boundary should reject the update?
- what does staged rollout limit?
- what evidence proves the vendor chain?

## Defensive takeaway
Signatures only matter when the verifier pins the right key and the digest is tied to an approved release. Treat ground software distribution as an untrusted supply chain with staged deployment and a tested rollback.

## Concept check
update flow diagram; key custody table; 3-question quiz on provenance vs signature validity.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
