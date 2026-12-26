# Configuration Backup with Oxidized

**Track:** neteng | **Level:** 3 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A mock Oxidized repository has device config history and diffs. A running config differs from the last approved backup (rogue ACL change). Identify the device, the diff line, and the rollback/approval action.

## Objective
Detect configuration drift, interpret diffs, and use backups for rolled-back change with audit evidence.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /oxidized/devices` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List devices and last backup; (2) Diff latest vs prior; (3) Identify unauthorized change; (4) Simulate restore and describe change control.

## Hints
- (5m) Check per-device diff timestamps
- (25m) ACL changes often start with `access-list`
- (45m) Restore must be approved and recorded.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Config backup is a control only if diffs are monitored and restores are authorised, logged, and tested.

## Concept check
backup lifecycle; drift alert; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
