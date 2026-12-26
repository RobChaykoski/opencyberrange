# API8 — API Misconfiguration Review

**Track:** web | **Level:** 12 | **Difficulty:** beginner | **Time:** 45 minutes

## Scenario
A mock API has suspicious response headers, verbose stack traces, and a permissive CORS policy with credentials. Review responses, locate the misconfigurations, and write the hardened configuration checklist.

## Objective
Identify API misconfiguration, information leakage, and unsafe CORS.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/health` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Review headers and error responses; (2) Observe stack trace and wildcard origin; (3) Determine impact; (4) Write hardened checklist.

## Hints
- (5m) Check `Access-Control-Allow-Origin`
- (20m) A stack trace leaks framework/paths
- (35m) Wildcard + credentials is invalid/dangerous.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Misconfiguration is the easy path to information disclosure; fail closed on origins, hide internals, and document safe headers.

## Concept check
header review table; error handling policy; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
