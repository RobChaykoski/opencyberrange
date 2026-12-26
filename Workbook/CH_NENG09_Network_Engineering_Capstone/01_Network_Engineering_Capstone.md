# Network Engineering Capstone — Secure Campus Segmentation

**Track:** neteng | **Level:** 9 | **Difficulty:** advanced | **Time:** 150 minutes

## Scenario
Design and defend a small campus network: reconcile NetBox, fix firewall segmentation, enforce NAC quarantine, map identity to network roles, automate a change with NAPALM, and produce a network security report with residual risk.

## Objective
Combine source of truth, monitoring, segmentation, NAC, identity, and automation into an evidence-backed design review.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Reconcile inventory and topology; (2) Fix policy and NAC issues; (3) Apply an automated change safely; (4) Produce report: diagram, findings, changes, residual risk; (5) Recommend one monitoring improvement.

## Hints
- (20m) Start with the topology/source of truth
- (60m) Segmentation and NAC findings must include tests
- (110m) Report must state one residual risk and owner.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
A defensible network is a reconciled source of truth, explicit policy, tested segmentation, and automation with verification.

## Concept check
design template; change plan; 5-question concept check.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
