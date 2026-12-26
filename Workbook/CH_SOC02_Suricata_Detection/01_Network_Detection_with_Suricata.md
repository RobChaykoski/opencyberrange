# Network Detection with Suricata

**Track:** soc | **Level:** 2 | **Difficulty:** beginner | **Time:** 75 minutes

## Scenario
Use a synthetic Suricata rule and capture to distinguish a periodic C2 beacon from normal scheduled updates, write a rule, and record a disposition.

## Objective
Write a targeted Suricata rule with a benign near-match test and triage an alert.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /suricata/rules` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Baseline beacon interval and user agent; (2) Write a rule matching the beacon and not the benign update; (3) Explain false positives; (4) Record disposition and severity.

## Hints
- (10m) Periodicity matters more than a single request
- (30m) Use a benign update to test
- (55m) A rule that matches every POST is noise.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Network detections need behavioural thresholds and benign tests; an analyst must still confirm with context.

## Concept check
rule anatomy; false-positive note; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
