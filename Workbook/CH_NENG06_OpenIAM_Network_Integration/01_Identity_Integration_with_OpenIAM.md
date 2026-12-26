# Identity Integration with OpenIAM

**Track:** neteng | **Level:** 6 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock OpenIAM provisioning bridge grants network admin access from an HR group attribute. A stale group entry gives a vendor contractor network admin. Trace the mapping, fix the role rule, and verify provisioning.

## Objective
Connect identity lifecycle to network access and enforce least privilege through role mapping.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /openiam/users` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read role mappings; (2) Find stale membership granting netadmin; (3) Fix role mapping to approved group; (4) Verify user loses netadmin and keeps required read role.

## Hints
- (10m) Follow user→group→role
- (35m) Contractors need time-bound access
- (60m) A role change must revoke sessions.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Network access must follow identity lifecycle; role mappings need owners, expiry, and re-verification.

## Concept check
role mapping diagram; JML flow; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
