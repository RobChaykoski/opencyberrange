# API10 — Unsafe Upstream Consumption

**Track:** web | **Level:** 12 | **Difficulty:** advanced | **Time:** 75 minutes

## Scenario
A mock service consumes JSON/XML from an upstream partner without size limits, schema validation, or trust checks. Send a crafted upstream response that injects unexpected fields/oversized body through the mock integration, show the impact, and design a safe consumer.

## Objective
Identify unsafe third-party API consumption and harden with schema validation, limits, timeout/circuit breaker, and trust boundaries.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/upstream/mock` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Inspect consumer behavior; (2) Craft oversized/malformed/extra-field upstream payload; (3) Show impact (e.g., stored extra field or error leak); (4) Write safe-consumption checklist.

## Hints
- (10m) Look at response parsing boundaries
- (35m) A partner payload is untrusted input
- (60m) Limits + schema + timeout + circuit breaker are the baseline.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Third-party APIs are untrusted inputs; validate their payloads, cap size/time, fail closed, and isolate the integration.

## Concept check
trust boundary diagram; consumer checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
