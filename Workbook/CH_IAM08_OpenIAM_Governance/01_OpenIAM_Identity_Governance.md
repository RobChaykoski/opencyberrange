# OpenIAM Identity Governance — Roles, SoD, and Certification

**Track:** identity | **Level:** 6 | **Difficulty:** advanced | **Time:** 120 minutes

## Scenario
A governance simulation models OpenIAM concepts: role definitions, entitlement mining, separation-of-duties policies, and access certification. Find the toxic role combination, run a certification campaign for a synthetic manager, and write the governance decision.

## Objective
Model roles and entitlements, enforce separation of duties, and run an evidence-backed certification campaign.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /roles` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Map roles to entitlements; (2) Find the role combo violating `approve_vendor` + `create_vendor`; (3) Launch a certification campaign and record one approve/revoke decision; (4) Write the SoD policy and compensating control.

## Hints
- (15m) Build a role-entitlement matrix first
- (45m) The SoD policy names forbidden pairs
- (80m) A compensating control needs owner and monitoring evidence.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Governance turns identities into accountable decisions. Mine roles from real entitlements, define forbidden combinations, certify on a cadence, and keep the evidence.

## Concept check
role mining table; SoD policy design; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
