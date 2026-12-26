# Reduce an Over-Privileged Skill (AST03)

**Track:** ai | **Level:** 3 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A skill requests file read, shell, network egress, and secret access for a workflow that only summarises local Markdown. List permissions, map each to the workflow, and remove every unused permission while proving the workflow still succeeds.

## Objective
Build a permission matrix and apply least privilege to an agent skill.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /skill/permissions` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List requested tools/scopes; (2) Map each to workflow steps; (3) Apply reduced permission set; (4) Run workflow under reduced scope and show success.

## Hints
- (10m) Start from what the workflow actually calls
- (25m) Network and shell are almost never needed for summarisation
- (45m) Success under reduced permissions is the proof.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Agent permissions should be a minimal capability set with a proven workflow, not a default allow list.

## Concept check
permission matrix; workflow mapping; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
