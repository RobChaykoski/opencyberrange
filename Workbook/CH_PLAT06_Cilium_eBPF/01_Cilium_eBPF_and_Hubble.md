# Cilium eBPF Networking, Security, and Hubble

**Track:** platform | **Level:** 6 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A mock Cilium policy simulator has two namespaces and one allowed frontend→api flow. Write a L4/L7 network policy that blocks lateral movement from a compromised frontend pod to a database namespace, then verify the simulated Hubble flow verdict is `DROPPED`.

## Objective
Apply Cilium network policy, interpret Hubble flow verdicts, and explain eBPF observability limits.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /cilium/policies` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Map intended flows; (2) Write default-deny plus explicit allow DNS/api; (3) Simulate compromised flow and show drop; (4) Explain what Hubble sees and what it does not.

## Hints
- (10m) Cilium policy selects endpoints by labels
- (35m) DNS egress is easy to forget
- (65m) A drop verdict needs a policy trace; a missing flow may be no traffic.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
eBPF policy enforces identity-based flows; observability helps only when paired with explicit policy intent and a tested allowlist.

## Concept check
endpoint label map; Hubble verdict table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
