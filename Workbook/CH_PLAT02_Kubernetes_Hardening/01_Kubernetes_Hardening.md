# Kubernetes Fundamentals and Hardening

**Track:** platform | **Level:** 2 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock cluster manifest set includes a privileged pod, a service account bound to cluster-admin, and no NetworkPolicy. Identify each, apply the simulated policy fix, and verify the manifest gate.

## Objective
Apply Kubernetes RBAC, Pod Security, and network policy; explain blast radius.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /k8s/manifests` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Find privileged pod and overbroad binding; (2) Add NetworkPolicy default-deny; (3) Patch service account scope; (4) Validate.

## Hints
- (10m) Check `securityContext` and `ClusterRoleBinding`
- (35m) A default-deny policy needs explicit allow for DNS
- (65m) Service account tokens should be projected and short-lived.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
Kubernetes security is RBAC + admission + network policy + least-privileged identities; any one alone is incomplete.

## Concept check
RBAC model; PSS/NetworkPolicy table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
