# NTN Access Handover — Trusting an Unverified Neighbour

**Track:** ntn | **Level:** 3 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A simulated satellite-5G access node hands a session to a neighbour cell. The handover policy trusts a neighbour list entry without verifying its identity evidence. Model the trust decision, show the abuse, and state the control and its cost.

## Objective
Model a handover trust decision, identify the missing neighbour verification, prove the accepted handover, and state a control with operational cost.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /neighbours` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Read the neighbour list and the handover policy; list the evidence the policy requires for a neighbour.
2. Submit a handover request claiming the unverified neighbour identity; record the response.
3. Show the session log accepts the handover and what the attacker gains (session continuity vs data).
4. Propose mutual authentication, signed neighbour records, or an allowlist, and state the availability cost.

## Hints
- (5m) Compare policy fields with neighbour fields
- (20m) The request accepts a caller-supplied neighbour ID
- (45m) A control that blocks all handovers is not acceptable — explain the fallback cost.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, artifact, control rationale.

Answer these report questions:
- what evidence should the neighbour present?
- what is the availability cost of the control?
- which log detects an unverified handover?

## Defensive takeaway
A neighbour list is an allowlist only if entries are verified. Authenticate the peer before handing over a session, monitor handovers to unverified neighbours, and accept that strict verification can cost coverage during outages.

## Concept check
trust decision table; cost/availability trade-off; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
