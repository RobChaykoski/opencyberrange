# Mission Resilience Case — Fault, Weak Command, Operator Error

**Track:** ntn | **Level:** 4 | **Difficulty:** advanced | **Time:** 120 minutes

## Scenario
A full simulated incident: a stuck reaction wheel, an unauthenticated mode change, and an operator's mistaken recovery action occur in one 45-minute window. Reconstruct the timeline, identify where FDIR expectations failed, and write a recovery plan with residual risk.

## Objective
Reconstruct the incident chain, judge the response against Fault Detection, Isolation and Recovery (FDIR) expectations, and deliver a recovery plan with stated residual risk.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /telemetry` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Build a UTC timeline from telemetry, command log, operator actions, and incident feed.
2. Separate technical fault, command flaw, and human error; cite evidence for each.
3. Compare actual response with the FDIR expectations; name one gap and one strength.
4. Write a recovery plan: safe-mode criteria, verification checks, residual risk, and a post-incident control change.

## Hints
- (15m) Sort all four sources into one table before interpreting
- (40m) The operator action is a symptom of the missing command record, not the root cause
- (80m) FDIR expects detection within one telemetry cycle and isolation without ground intervention where safe.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: timeline, recovery plan, triage note, artifact.

Answer these report questions:
- what was the earliest detectable signal?
- what would you automate?
- what risk remains after recovery?

## Defensive takeaway
Resilience is a system property: telemetry truth, command authentication, and human factors interact. Recover from the fault, but fix the control and detection gaps that let one fault become an incident.

## Concept check
FDIR expectation table; incident timeline template; 5-question capstone concept check.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
