# Access Review and Joiner/Mover/Leaver

**Track:** identity | **Level:** 5 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
An employee moved from finance to engineering last quarter. The mock HR feed and access grants show a missing mover revocation. Run an access review, identify the stale entitlement, and write a JML checklist that prevents recurrence.

## Objective
Perform an access review against a role model, detect mover/leaver drift, and design evidence-backed JML controls.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /hr/events` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Join HR events to current entitlements; (2) List entitlements that no longer match role; (3) Produce a review decision for each flagged row (revoke/retain with reason); (4) Write a JML control checklist with review cadence.

## Hints
- (10m) Compare `effective_role` with `entitlements`
- (25m) The mover event lacks a revoke ticket
- (45m) Access reviews need owner and evidence, not just a checkbox.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Joiners get access, movers change it, leavers lose it — automatically and with evidence. A stale entitlement is a standing breach waiting for an account compromise.

## Concept check
JML state machine; review evidence table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
