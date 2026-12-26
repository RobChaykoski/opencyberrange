# Platform Engineering Capstone — Secure Delivery Pipeline

**Track:** platform | **Level:** 9 | **Difficulty:** advanced | **Time:** 150 minutes

## Scenario
Build and defend a mock delivery path: container image build → signed supply chain → Kubernetes deployment with restricted policy → Terraform-provisioned namespace → Ansible baseline → mesh policy. One component in the provided fixture is deliberately misconfigured; find it, fix it, and produce a review report.

## Objective
Evaluate an end-to-end platform change for security and operability, and produce evidence-backed findings and remediation.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Review all stages and list trust boundaries; (2) Identify the single planted flaw; (3) Apply fix across fixtures and validate; (4) Write a platform security review with one residual risk.

## Hints
- (20m) Walk the artifact from source to running pod
- (60m) Signing or policy alone is not enough if admission allows privileged pods
- (110m) Report must cite component, evidence, fix, and residual risk.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
Platform security is a path, not a product: every stage must verify the artifact it receives and restrict what it can do.

## Network Engineering and Infrastructure (`neteng`)

## Concept check
delivery path diagram; review template; 5-question concept check.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
