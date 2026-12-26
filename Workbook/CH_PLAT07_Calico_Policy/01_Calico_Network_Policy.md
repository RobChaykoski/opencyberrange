# Calico Network Policy and eBPF

**Track:** platform | **Level:** 7 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A mock Calico policy simulator exposes a pod that can reach the cloud metadata IP. Write a GlobalNetworkPolicy that denies egress to the metadata address while allowing DNS and application egress, and compare Calico policy semantics with Cilium.

## Objective
Write Calico network policy, test egress controls, and explain CNI policy differences without running two CNIs at once.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /calico/policies` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Simulate current allowed flows; (2) Write deny-metadata + allow-DNS/app policy with proper selector; (3) Simulate attack flow returns denied; (4) Compare Calico vs Cilium model in one paragraph.

## Hints
- (10m) Metadata endpoint is link-local
- (35m) Calico policy is deny/allow ordered with explicit egress
- (65m) The scenario uses one CNI — do not mix.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
Cloud metadata is a credential endpoint; block it from workloads unless required and policy-test every egress exception.

## Concept check
policy ordering; egress controls; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
