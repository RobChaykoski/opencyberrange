# Federation — SAML and OIDC Trust Boundaries

**Track:** identity | **Level:** 5 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A federated mock service trusts a SAML IdP; the SP accepts an unsigned assertion and matches the wrong NameID attribute. Demonstrate the trust flaw in the simulator, explain the OIDC equivalent, and write a federation hardening checklist.

## Objective
Validate SAML signature and attribute mapping, compare OIDC validation, and apply least-privilege federation.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /saml/config` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Inspect SP metadata and config for signature requirement; (2) Submit a synthetic unsigned assertion and observe acceptance; (3) Identify the NameID conflict and its authorization impact; (4) Write a checklist for SAML/OIDC trust.

## Hints
- (10m) Check `WantAssertionsSigned`
- (30m) NameID should be immutable, not email
- (55m) Compare the OIDC `sub`/`iss`/`aud` contract.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Federation is a contract over signed assertions. Verify signatures, audience, conditions, and immutable identity; never trust an unsigned assertion or mutable email as identity.

## Concept check
assertion flow diagram; validation matrix; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
