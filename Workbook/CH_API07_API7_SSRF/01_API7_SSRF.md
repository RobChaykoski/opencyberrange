# API7 — SSRF and Outbound Fetch Design

**Track:** web | **Level:** 12 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A mock webhook tester fetches a user-supplied URL. Use it to reach a synthetic internal metadata endpoint on the mock host, read the synthetic flag, then fix with destination allowlist/resolution checks and egress restrictions.

## Objective
Demonstrate server-side request forgery and design safe outbound fetch.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Test normal external-looking URL; (2) Probe localhost/RFC1918/link-local and alternate encodings against mock; (3) Read synthetic metadata flag; (4) Fix: allowlist hosts, re-resolve DNS, block private ranges, egress deny.

## Hints
- (10m) Try URL forms
- (35m) The mock metadata service is on the same lab network
- (65m) Blocking string "127.0.0.1" is bypassable — resolve and validate addresses plus redirects.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Never let the server fetch arbitrary destinations; validate resolved address, allowlist destinations, and restrict egress.

## Concept check
fetch architecture; allowlist/redirect controls; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
