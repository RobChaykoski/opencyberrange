# API4 — Pagination and Rate-Limit Behaviour

**Track:** web | **Level:** 12 | **Difficulty:** beginner | **Time:** 45 minutes

## Scenario
A public search endpoint accepts an unlimited `page_size` and has no rate limit, letting a learner pull the synthetic user directory quickly. Measure the behaviour, find the missing cap, and write limits with 429 + Retry-After behavior.

## Objective
Apply pagination caps, resource limits, and correct rate-limit responses.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/health` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Request page_size values and record row counts/latency; (2) Test burst requests; (3) Identify missing cap and response behavior; (4) Specify capped pagination + per-route rate limit.

## Hints
- (5m) Start at page_size=10 then 1000
- (20m) A rate limiter must return 429 and Retry-After
- (35m) Cap page_size server-side regardless of client input.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Resource consumption is a security control: cap pages, limit rates, and tell clients when to retry.

## Concept check
pagination patterns; 429 semantics; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
