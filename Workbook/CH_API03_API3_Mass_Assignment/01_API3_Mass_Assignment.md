# API3 — Mass Assignment and Property Exposure

**Track:** web | **Level:** 12 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A profile update endpoint accepts a JSON body and binds it to the user model. Add a `role` or `isAdmin` property in the update request and escalate. Then fix with an explicit response/request schema allowlist.

## Objective
Identify mass assignment and excessive data exposure, and fix with schema allowlists.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/profile` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read profile schema from response; (2) Send extra fields including `role`; (3) Show escalation or exposed sensitive fields; (4) Fix with allowlist/Pydantic schema and explicit serialization.

## Hints
- (5m) Compare response fields with editable fields
- (25m) Try fields the UI does not show
- (50m) A field being readable does not mean it is writable.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Treat API input and output schemas as explicit contracts; bind only allowlisted fields and project only needed data.

## Concept check
binding vs allowlist; response projection; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
