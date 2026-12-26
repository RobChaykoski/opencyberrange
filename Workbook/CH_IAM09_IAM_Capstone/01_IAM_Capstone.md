# IAM Capstone — Federated Access Incident

**Track:** identity | **Level:** 7 | **Difficulty:** advanced | **Time:** 150 minutes

## Scenario
A synthetic federated identity incident spans directory, IdP, SaaS application, and access review: a service account is compromised, a token is replayed through a wildcard redirect, and a stale entitlement enables data access. Reconstruct the chain, contain it, and produce an access-review remediation plan.

## Objective
Correlate identity telemetry across the IAM stack, contain an active identity incident, and design governance remediation.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /auth/log` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Build a UTC timeline from sign-in, token, directory, and entitlement events; (2) Identify the initial access and the three controls that failed; (3) Write containment actions in order (revoke sessions, disable account, rotate secret, restrict client); (4) Produce a remediation plan with owners and a verification step.

## Hints
- (20m) Start at the sign-in anomaly and follow token `jti`
- (60m) A revoke is not complete until sessions and refresh tokens are invalid
- (100m) The final report must cite at least four event IDs.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Identity incidents cross boundaries; containment must invalidate every token and secret, and remediation must fix the governance gap that let the stale entitlement exist.

## Vulnerability Management (`vm`)

## Concept check
incident report template; containment order; 5-question concept check.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
