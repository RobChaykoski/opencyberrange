# Housekeeping Integrity — Telemetry That Lies

**Track:** ntn | **Level:** 1 | **Difficulty:** beginner | **Time:** 45 minutes

## Scenario
Orbital Relay's ground archive holds yesterday's housekeeping snapshot, but the bus replayed the same window from seed. One field in the archive differs from the authentic bus copy. Find the discontinuity and prove which copy is authentic.

## Objective
Compare a signed/streamed bus telemetry copy with the ground archive, detecting and proving a single rewritten field.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /telemetry/digest` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Fetch both telemetry windows and identify differing fields and timestamps.
2. Verify the bus digest against the replayed stream; determine whether the bus copy is internally consistent.
3. Name the rewritten field, the earliest anomalous sample, and the algorithm that proves the archive copy is not authentic.
4. State one ground-segment control that would have prevented silent archive rewriting.

## Hints
- (5m) Diff field names and sample values before reading policy notes
- (15m) A hash manifest over each field's series gives a provenance anchor
- (25m) The archive's value is plausible but discontinuous at the boundary sample.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, artifact, control rationale.

Answer these report questions:
- which copy is authentic and why?
- what does a matching hash not prove?
- what ground-segment control prevents archive rewriting?

## Defensive takeaway
Store housekeeping with a signed or hash-chained digest at the point of collection. A mutable archive is evidence you cannot defend; a hash proves consistency, not that the original sensor was honest.

## Concept check
provenance chain diagram; observation vs interpretation table; 3-question quiz on trusted timestamps.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
