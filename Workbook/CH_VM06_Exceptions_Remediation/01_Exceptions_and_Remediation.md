# Exceptions and Remediation Workflow

**Track:** vm | **Level:** 6 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A legacy lab instrument cannot be patched this quarter. File a time-boxed exception with owner, business justification, compensating control, and expiry; reject a second request that lacks one of those fields.

## Objective
Apply an exception policy, distinguish acceptable risk from deferred work, and track expiry.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /exceptions` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read both exception requests; (2) Approve the valid one and reject the deficient one with reason; (3) Define expiry, review date, and compensating control; (4) State what happens at expiry.

## Hints
- (5m) Every required field is in the policy
- (20m) "No budget" is not a compensating control
- (40m) An exception without expiry is a permanent vulnerability.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
An exception is a documented, time-boxed risk decision — never a silent backlog deletion.

## Concept check
exception form; acceptance criteria; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
