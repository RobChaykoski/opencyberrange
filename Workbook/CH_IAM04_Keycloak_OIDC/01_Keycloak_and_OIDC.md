# Keycloak and OIDC — Clients, Mappers, and Token Trust

**Track:** identity | **Level:** 4 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock OIDC provider modelled on a Keycloak realm issues tokens to a ground application. The client configuration uses a wildcard redirect URI and a mapper copies an untrusted group claim into an admin role. Identify both, demonstrate the impact in the simulator, and write the hardened client profile.

## Objective
Validate OIDC redirect URIs and claim mappings, identify over-claiming, and design least-privilege mappers.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /realms/trailline/.well-known/openid-configuration` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read client settings and flag wildcard redirect URIs; (2) Request a token through the mock endpoint and decode `realm_access`/custom claims; (3) Show the mapper turns a user-controlled group into admin; (4) Fix redirect URI, mapper source, and audience checks.

## Hints
- (10m) The discovery document names issuers and endpoints
- (30m) Check `/clients` for `*`
- (55m) Compare the claim source (`user attribute`) with the intended directory group claim.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
The IdP is authoritative only if the client validates redirects, audience, and claim mapping. Never derive privileged roles from user-controlled attributes.

## Concept check
authorization-code flow; client hardening checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
