# Patch Validation

**Track:** vm | **Level:** 5 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A simulated host exposes a vulnerable mock service version. Apply the provided synthetic patch configuration, verify the version and service state, and run the regression check to prove the fix did not break the service.

## Objective
Verify remediation with before/after evidence and a regression test, and document rollback.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /patch/host` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Record pre-patch finding; (2) Apply simulated patch via documented endpoint; (3) Run verification and regression; (4) Write evidence and rollback plan.

## Hints
- (5m) Capture the before state
- (25m) A closed port can mean patched or broken — check the service
- (50m) Regression must test the business function.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
A patch is not validated until the vulnerability is closed and the business function still works. Record both.

## Concept check
change record; verification checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
