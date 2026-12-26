# API2 — Token Claims and Session Trust

**Track:** web | **Level:** 12 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A mock API accepts JWTs; one route trusts a role claim from the token without verifying signature algorithm and another never checks `exp`. Craft a tampered token from a valid one, access a privileged route, and write validation requirements.

## Objective
Identify broken authentication and token validation flaws and specify strict JWT validation.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/auth/token` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Decode valid token header/claims; (2) Test algorithm confusion/`alg:none` and expired token; (3) Access admin route with forged role claim; (4) Write validation checklist (alg allowlist, signature, iss/aud/exp, revocation).

## Hints
- (5m) Read the header algorithm
- (25m) `alg` must be pinned server-side
- (55m) Role claims must come from a trusted issuer and not be client-editable.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: request response, triage note, remediation fix.

Answer these report questions:
- which request/response proves the flaw?
- what is the impact?
- which control fixes it?

## Defensive takeaway
Never trust token claims you have not verified; pin the algorithm, validate claims, and keep tokens short-lived and revocable.

## Concept check
JWT validation table; revocation design; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
