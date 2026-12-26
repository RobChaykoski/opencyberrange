# NAC and Zero Trust with PacketFence

**Track:** neteng | **Level:** 5 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A mock PacketFence policy engine has an unregistered device on the IoT VLAN. Registration, profiling, and quarantine rules are mis-scoped so the device gets full access. Identify the device, fix the policy, and verify quarantine.

## Objective
Apply NAC policy: identify device, assign network profile, quarantine unregistered, and log the decision.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /pf/devices` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List devices and registration state; (2) Find unregistered device with open access; (3) Apply quarantine VLAN/policy; (4) Write logging/alert evidence.

## Hints
- (10m) Compare `registered` with VLAN assignment
- (30m) IoT devices may need a registration exception with owner
- (55m) Quarantine needs a remediation path.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Zero trust starts with knowing your devices and denying unknown ones by default, with an owned exception path.

## Concept check
onboarding flow; quarantine design; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
