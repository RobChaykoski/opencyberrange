# Istio Service Mesh — mTLS, Authorization, and Traffic Shift

**Track:** platform | **Level:** 8 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A mock Istio mesh runs in permissive mTLS mode and a workload trusts the `x-user` header from any caller. Enable strict mTLS, write an AuthorizationPolicy requiring authenticated principals, remove header trust, and simulate a spoofed request being denied.

## Objective
Apply mesh identity, mTLS strictness, and authorization policy; explain what the mesh does not cover.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /istio/mesh` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read mesh config and peer auth; (2) Apply strict mTLS + deny-by-default authz; (3) Simulate spoofed header request returns denied; (4) State mesh limit (host-level, egress bypass).

## Hints
- (10m) Permissive accepts plaintext and mTLS
- (35m) AuthorizationPolicy principals use SPIFFE IDs
- (65m) Mesh policy does not cover off-mesh traffic.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
A mesh gives workload identity and policy, but only strict mTLS and deny-by-default authz make it a trust boundary; off-mesh paths remain.

## Concept check
SPIFFE identity; authz policy structure; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
