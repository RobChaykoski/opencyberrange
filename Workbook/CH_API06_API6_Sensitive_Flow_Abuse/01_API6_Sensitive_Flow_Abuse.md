# API6 — Sensitive Flow Abuse Review

**Track:** web | **Level:** 12 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A mock password-reset flow accepts unlimited attempts and does not bind the reset token to the requester. Enumerate the flow, show the abuse (synthetic accounts only), and write the flow-hardening requirements.

## Objective
Review business flows for abuse and add throttling, binding, and audit signals.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/password/request` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Map flow states; (2) Test request throttling and token binding; (3) Show abuse impact; (4) Write controls: rate limit, token one-time/short TTL, account alerting, no enumeration.

## Hints
- (5m) Read responses for account enumeration
- (25m) A reset token should be single-use and bound
- (50m) Response times leak valid accounts.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Sensitive flows are attack surfaces; throttle them, avoid enumeration, bind and expire tokens, and alert on abnormal patterns.

## Concept check
flow map; abuse checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
