# Ground-Segment Authorisation — Policy vs Behaviour

**Track:** ntn | **Level:** 2 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
Orbital Relay's ground policy says only the engineering role may issue `set_mode`, and only the flight director may issue `safe_mode`. A capture shows an operator account reaching a command its role should not hold. Prove the gap from the ground log and fix the authorisation rule.

## Objective
Compare stated role policy with actual command authorisation, identify the missing check, and propose enforcement with audit evidence.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /roles/policy` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Read the policy matrix and map each role to allowed commands.
2. Find audit rows where the acting role was not allowed the command; correlate with accepted count.
3. Identify the enforcement point where the check was skipped (UI-only vs server-side).
4. Write a least-privilege authorisation fix and one audit alert.

## Hints
- (5m) Compare `role` and `command` columns against the policy table
- (20m) The UI hid the button but the API accepted the request
- (35m) Check whether the audit log records both the requested and effective role.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- where should authorisation be enforced?
- what evidence proves it happened?
- how would you alert on future violations?

## Defensive takeaway
A hidden button is not authorisation. Enforce role-to-command policy on the server, deny by default, and log the identity and role of every command attempt.

## Concept check
role-command matrix; enforcement-point diagram; 3-question quiz on client-side checks.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
