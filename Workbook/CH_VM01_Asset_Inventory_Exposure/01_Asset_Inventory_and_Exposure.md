# Asset Inventory and Exposure

**Track:** vm | **Level:** 1 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A small organisation has a partial CMDB and a live /24 synthetic scan snapshot. Find the shadow asset missing from the inventory, record it with owner and criticality, and prioritise the exposed admin interface.

## Objective
Build an authoritative asset inventory from discovery evidence and identify unmanaged exposure.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /inventory/cmdb` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Diff scan hosts against CMDB; (2) Enrich the missing host with services and a synthetic owner from the ticket system; (3) Rank exposures by criticality and reachability; (4) Write an inventory update and an exposure ticket.

## Hints
- (5m) Start with host names, not ports
- (20m) One scan host has no CMDB row
- (40m) An admin port reachable from the user VLAN is higher risk than an unknown device offline.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
You cannot manage what you cannot see. Reconcile discovery with CMDB regularly and give every asset an owner.

## Concept check
inventory fields; exposure scoring table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
