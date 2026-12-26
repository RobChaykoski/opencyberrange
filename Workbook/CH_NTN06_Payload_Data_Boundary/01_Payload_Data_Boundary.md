# Payload Data Boundary — Crossing into Housekeeping

**Track:** ntn | **Level:** 3 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
During a mission review, a customer identifier appears in the telemetry stream that should contain only housekeeping fields. The payload processor and bus share a serialisation helper. Find the leaked record, trace the path, and write a classification decision.

## Objective
Detect payload data crossing into housekeeping, trace the data boundary failure, and produce a written classification and remediation decision.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /telemetry` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Compare telemetry field names against the housekeeping schema; find undocumented fields.
2. Identify the record containing a payload-scoped identifier and count occurrences.
3. Trace which component emitted it and where validation failed.
4. Write a classification decision: data class, owner, retention, remediation, and residual risk.

## Hints
- (5m) Schema diff before grep
- (20m) Field names may be nested under `extra`
- (40m) Cross-reference the payload log by timestamp and identifier.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, classification decision, triage note.

Answer these report questions:
- what classification applies?
- who owns the field?
- what is the retention risk?
- which validation should reject it?

## Defensive takeaway
Housekeeping and payload are separate data classes with separate owners. Enforce schema allowlists at the boundary, test the contract, and treat leaked payload fields as a privacy/reporting incident, not a cosmetic bug.

## Concept check
data-flow diagram; classification labels; 3-question quiz on boundary validation.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
