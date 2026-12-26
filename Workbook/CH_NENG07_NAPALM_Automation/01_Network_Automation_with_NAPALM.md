# Network Automation with NAPALM

**Track:** neteng | **Level:** 7 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock NAPALM change workflow proposes an interface/VLAN change across two simulated switches. One template removes NTP configuration; the validation check should fail before commit. Fix the template, validate, and commit only the approved change.

## Objective
Apply a safe automation loop: retrieve state, render intended config, validate, diff, commit, verify.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /napalm/devices` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Retrieve current state; (2) Render intended change; (3) Validate and find NTP regression; (4) Fix template and commit; verify state.

## Hints
- (10m) Compare intended vs running with diff
- (30m) Validation rules include NTP/DNS/management reachability
- (60m) A commit without verify is incomplete.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Network automation needs validation gates and post-change verification; one missing line can break time sync and monitoring.

## Concept check
automation loop; validation rules; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
