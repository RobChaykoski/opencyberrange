# API1 — Basket Object Authorization

**Track:** web | **Level:** 12 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A mock shop API exposes baskets by numeric id. User A can read and modify user B's basket by changing the id. Find the missing object-level authorization check, demonstrate the read and write, and write the fix.

## Objective
Identify and fix broken object-level authorization on a state-changing API route.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/login` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Enumerate API routes with the OpenAPI fixture; (2) Capture A's basket id and access B's; (3) Prove write impact (add item); (4) Fix: derive basket from session user, server-side ownership check.

## Hints
- (5m) Try sequential IDs with your own token
- (20m) Compare response owner field with token subject
- (45m) A client-side hidden field is not authorization.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Object authorization belongs on the server for every object id, on read and write.

## Concept check
BOLA/IDOR model; ownership test matrix; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
