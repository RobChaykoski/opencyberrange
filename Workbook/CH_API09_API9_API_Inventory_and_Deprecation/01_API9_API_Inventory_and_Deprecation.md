# API9 — API Inventory and Deprecation

**Track:** web | **Level:** 12 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
An OpenAPI inventory is missing a legacy v1 endpoint that still accepts basic auth and exposes user data. Discover the shadow endpoint from traffic logs, add it to the inventory with owner/version, and write a deprecation plan.

## Objective
Maintain API inventory and lifecycle, and safely retire shadow/deprecated endpoints.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /openapi.json` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Diff traffic routes against OpenAPI; (2) Call shadow endpoint and inspect auth; (3) Add inventory entry with owner/data class/version; (4) Write deprecation plan with consumer notice and sunset.

## Hints
- (5m) Traffic logs reveal unlisted routes
- (25m) Basic auth on legacy is the finding
- (45m) Deprecation needs a migration path, not immediate deletion.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Unknown APIs are unmanaged risk; reconcile traffic with inventory and deprecate legacy paths with notice and verification.

## Concept check
inventory fields; deprecation timeline; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
