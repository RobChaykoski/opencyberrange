# Telemetry Foundations

**Track:** soc | **Level:** 1 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A small SOC has telemetry from endpoint, network, and cloud sources with one host missing Sysmon and one source sending timestamps 15 minutes in the future. Build a telemetry inventory, find the gaps, and write the collection requirement.

## Objective
Inventory telemetry sources, identify coverage and clock gaps, and align collection with minimum-necessary data.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /sources` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List sources, coverage, and expected fields; (2) Detect missing source and clock skew; (3) Prioritise the gap to close; (4) Write a collection requirement with privacy note.

## Hints
- (5m) Inventory by asset, not by tool
- (20m) Compare clock offset field to reference
- (40m) Minimum necessary means no keystrokes or history.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Detection depends on telemetry you actually receive, on time, from the right assets.

## Concept check
source/coverage matrix; clock sync check; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
