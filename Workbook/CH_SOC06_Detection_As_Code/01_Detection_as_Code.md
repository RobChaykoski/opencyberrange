# Detection as Code

**Track:** soc | **Level:** 6 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A local CI fixture validates Sigma rules and deploys them to a mock SIEM only when the pull request passes tests and review. Break the pipeline's review gate in a branch fixture, show the rejection, and repair the rule plus test.

## Objective
Treat detections as reviewed code: test positive/negative cases, require review, and deploy only passing rules.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /pipeline/run` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Inspect rule tests and review policy; (2) Submit a failing rule and record rejection reason; (3) Fix rule and add benign test; (4) Show passing deploy to mock SIEM with version/hash.

## Hints
- (10m) A rule change is a code change
- (35m) Missing negative test must block
- (60m) Record commit/rule hash as deploy evidence.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Versioned, tested, reviewed detections keep a SOC consistent; untracked rule edits are supply-chain risk.

## Concept check
pipeline stages; rule review checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
