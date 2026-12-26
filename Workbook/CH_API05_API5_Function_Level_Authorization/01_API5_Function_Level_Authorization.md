# API5 — Function-Level Authorization on an Admin Route

**Track:** web | **Level:** 12 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A mock API has an admin route hidden from the UI but still routed; a normal user token can call it directly. Find the route in the API inventory, call it, show the impact, and implement role-based authorization with deny-by-default.

## Objective
Identify broken function-level authorization and enforce role checks on every route.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/admin/users` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Compare OpenAPI routes with UI links; (2) Call admin route with normal token; (3) Read/modify synthetic setting; (4) Add server-side role dependency and test matrix.

## Hints
- (5m) Hidden UI is not security
- (20m) Check the route's auth dependency
- (45m) Admin role must be checked server-side and tested for both roles.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Every route needs server-side function authorization; hiding endpoints in the UI is not access control.

## Concept check
route inventory; RBAC test matrix; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
