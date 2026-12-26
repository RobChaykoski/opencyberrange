# Authentik and MFA — Policy Bindings and Recovery Paths

**Track:** identity | **Level:** 4 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A mock Authentik-style policy engine protects an internal application. The application lacks a policy binding, and a recovery flow can reset MFA without re-verification. Find both gaps and write the hardened flow.

## Objective
Apply policy bindings per application, evaluate MFA enforcement, and design a recovery flow that does not bypass assurance.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /applications` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List applications and bound policies; find the unbound app; (2) Attempt login with password only and show it succeeds; (3) Walk the recovery flow and find the missing identity proof; (4) Recommend per-app binding, WebAuthn/TOTP fallback, recovery codes with re-auth.

## Hints
- (10m) An unbound application inherits no policy
- (25m) Recovery should require the same assurance as login
- (45m) Recovery codes are single-use and must alert on use.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
MFA is only enforced where policy is bound. Recovery is an authentication path and must meet the same assurance bar.

## Concept check
policy binding model; recovery hierarchy table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
