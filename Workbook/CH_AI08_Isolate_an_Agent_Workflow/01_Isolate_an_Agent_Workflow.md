# Isolate an Agent Workflow (AST06)

**Track:** ai | **Level:** 4 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
Draw the agent, tool, and data boundaries for a summary workflow. Confirm no egress, no host mount, and no shared secret; run the isolation check, test teardown and state reset, and document any exception.

## Objective
Specify and verify isolation boundaries for an agent workflow.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /container/config` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Map components and trust boundaries; (2) Inspect network/mounts/env; (3) Fix any egress or mount; (4) Run teardown and show state reset.

## Hints
- (10m) Check network policy, volume mounts, and env vars
- (30m) Shared model keys are secrets too
- (55m) Teardown must confirm no residual workspace.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Agent isolation means no implicit egress, no host mounts, scoped secrets, and a verified reset between runs.

## Concept check
boundary diagram; isolation checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
