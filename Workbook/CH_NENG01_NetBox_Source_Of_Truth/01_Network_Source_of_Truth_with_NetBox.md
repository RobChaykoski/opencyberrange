# Network Source of Truth with NetBox

**Track:** neteng | **Level:** 1 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A mock NetBox API holds sites, racks, devices, interfaces, prefixes, and VLANs for a small campus. One interface is assigned to a VLAN that does not match its prefix. Find the mismatch, correct it via the mock API, and verify.

## Objective
Read a network source-of-truth model and reconcile IPAM/VLAN/device data.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /netbox/api/sites` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Query sites/prefixes/VLANs; (2) Join interface VLAN and prefix allocation; (3) Find inconsistency; (4) Update mock record and verify.

## Hints
- (5m) A prefix carries a VLAN id
- (20m) Join on prefix containment
- (40m) Fix the record, not the query.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
A source of truth is only useful when it is reconciled; automate drift checks for VLAN/prefix/device data.

## Concept check
data model diagram; IPAM reconciliation; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
