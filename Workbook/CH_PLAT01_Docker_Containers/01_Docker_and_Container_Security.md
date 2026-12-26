# Docker and Container Security

**Track:** platform | **Level:** 1 | **Difficulty:** beginner | **Time:** 75 minutes

## Scenario
A synthetic Docker configuration review exposes a container running privileged with the host root mounted and a hardcoded secret in its environment. Identify the three issues and write a hardened compose fragment.

## Objective
Review container configuration, recognise privilege escalation and secret exposure, and apply least privilege.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /compose/unsafe` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Inspect compose fixture; (2) Identify `privileged`, host bind, and env secret; (3) Write safe alternatives; (4) Validate summary.

## Hints
- (5m) Read `security_opt`, `volumes`, and `environment`
- (25m) Capabilities beat privileged
- (50m) Secrets belong in a secret store, not env.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
Containers share the kernel; least privilege, read-only filesystems, and external secrets are baseline.

## Concept check
capabilities table; compose hardening checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
