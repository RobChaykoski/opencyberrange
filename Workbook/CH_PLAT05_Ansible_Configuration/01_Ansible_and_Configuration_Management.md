# Ansible and Configuration Management

**Track:** platform | **Level:** 5 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A playbook fixture sets `no_log: false` around a password task, uses `shell` with untrusted input, and leaves SSH password auth enabled. Find each issue, fix the playbook, and validate with a dry-run check.

## Objective
Apply secure configuration management: least privilege, no logged secrets, validated changes, and vault/secret handling.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /ansible/playbooks` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Lint and read playbook; (2) Identify secret logging and injection risk; (3) Fix with `no_log: true`, argument-safe modules, vault reference; (4) Validate dry run.

## Hints
- (10m) `shell` with templated variables is a code smell
- (30m) `no_log` belongs on tasks that touch secrets
- (55m) Dry-run first, then limited host scope.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
Configuration management is privileged automation; lint it, vault its secrets, and keep it idempotent and reviewable.

## Concept check
task checklist; secret handling; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
