# Insecure Metadata and Hidden Keys (AST04)

**Track:** ai | **Level:** 3 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A manifest contains duplicate, hidden, and nested keys that make a naive parser and a safe parser disagree. Show the disagreement, identify which key is attacker-controlled, and write a schema/rejection rule.

## Objective
Detect parser differentials in structured skill metadata and specify a strict import schema.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /manifest/ambiguous` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Compare naive vs safe parse output; (2) Find the duplicate/nested key that changes meaning; (3) Write rejection rule (duplicate keys, unknown fields); (4) Demonstrate safe parse rejection.

## Hints
- (10m) JSON duplicate keys and YAML nesting behave differently
- (25m) Find where values differ between modes
- (45m) Rejection should be explicit and logged.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Ambiguous metadata hides intent; strict parsing with duplicate/unknown-field rejection prevents parser confusion.

## Concept check
parser differential table; schema rejection rules; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
