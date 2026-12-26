# Scanner Bypass and Behavioural Review (AST08)

**Track:** ai | **Level:** 4 | **Difficulty:** advanced | **Time:** 75 minutes

## Scenario
Bypass a naive keyword scanner with a benign paraphrase of a disallowed instruction, explain why the scanner missed the behaviour, and write a behavioural check plus human review step. Use no real malicious payload.

## Objective
Evaluate the limits of keyword scanning for agent skills and design layered review controls.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /scanner/scan` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read scanner rules; (2) Create benign paraphrase that changes meaning but misses keywords; (3) Show scanner passes while behavioural policy flags it; (4) Write review step and false-negative risk note.

## Hints
- (10m) Scanner looks for exact words
- (30m) Describe behaviour, not keywords
- (55m) The fix is layered: structural rules + behaviour check + human review.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Keyword scanners are a speed bump; agent-skill safety needs behavioural checks, least privilege, and human review.

## Concept check
false-negative analysis; review workflow; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
