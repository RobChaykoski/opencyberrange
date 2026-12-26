# Terraform and Infrastructure as Code

**Track:** platform | **Level:** 4 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A Terraform plan fixture creates a publicly readable storage bucket and puts a secret in a plaintext output/state. Review plan JSON, fix both, and explain state security.

## Objective
Review IaC plans for exposure and secrets, apply secure defaults, and protect state.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /iac/plan` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read plan resources and outputs; (2) Find public ACL and sensitive output; (3) Apply fix: private bucket, encrypted remote state, no secrets in outputs; (4) Validate.

## Hints
- (10m) Look at ACL/PublicAccessBlock and output values
- (35m) State holds everything Terraform knows
- (60m) A sensitive flag only hides display, not storage.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
IaC mistakes become cloud-wide faster than manual ones. Review plans, default deny, and treat state as sensitive production data.

## Concept check
plan review checklist; state protection; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
