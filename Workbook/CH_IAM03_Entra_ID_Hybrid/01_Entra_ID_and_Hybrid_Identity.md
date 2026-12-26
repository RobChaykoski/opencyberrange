# Entra ID and Hybrid Identity — Sync Trust and Conditional Access

**Track:** identity | **Level:** 3 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A simulated hybrid identity lab shows an on-premises directory synced to a mock cloud directory via the sync service account. Find the overly broad cloud role assignment, test a conditional-access gap, and recommend least-privilege role and sync scoping.

## Objective
Explain hybrid identity trust, evaluate privileged role assignments, and design Conditional Access with break-glass exceptions.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /entra/users` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Map synced accounts and their cloud roles; (2) Find the account with a privileged cloud role and its source; (3) Attempt a sign-in without MFA under a legacy policy; (4) Write a role/CA policy recommendation with a break-glass exception.

## Hints
- (10m) Compare `/entra/roles` with `/entra/sync/config` scope
- (30m) Legacy authentication bypasses modern CA if not blocked
- (55m) Break-glass accounts need monitoring, not exclusion forever.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Sync is a trust boundary; a compromised sync account can become cloud admin. Scope it tightly, require MFA for privileged roles, and monitor role changes.

## Concept check
sync scope diagram; CA policy matrix; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
