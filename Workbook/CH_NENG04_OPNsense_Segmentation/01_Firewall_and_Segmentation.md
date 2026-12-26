# Firewall and Segmentation with OPNsense/pfSense

**Track:** neteng | **Level:** 4 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock firewall rule set for a small utility separates IT, management, and OT VLANs. An `allow any` rule above the OT policy lets users reach a PLC segment. Find the shadowed rule, reorder/fix, and test intended vs unintended flows.

## Objective
Read firewall rules with ordering, write least-privilege policy, and test flows.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /firewall/rules` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read zones/rules; (2) Find shadowed rule; (3) Apply fixed rule set with default deny; (4) Test allowed flow and blocked OT flow.

## Hints
- (10m) Order matters top-down
- (30m) Default deny must come after intended allows
- (60m) Test both directions, not only one.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Firewall security is rule ordering plus explicit deny; a permissive shadow rule defeats every good rule below it.

## Concept check
rule ordering; zone design; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
