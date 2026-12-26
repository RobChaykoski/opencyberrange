# Detect Update Drift (AST07)

**Track:** ai | **Level:** 4 | **Difficulty:** beginner | **Time:** 45 minutes

## Scenario
A skill is pinned by version and digest. Replace one byte in a local copy, show verification fails, and show the safe fallback uses the last verified version without network egress.

## Objective
Verify integrity on update and apply a fail-closed fallback.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /skill/pinned` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Compare digest; (2) Show drifted copy rejected; (3) Demonstrate fallback to pinned verified copy; (4) Record an alert.

## Hints
- (5m) Compute SHA-256, do not compare version strings
- (15m) Fallback must not fetch unpinned content
- (30m) Log the drift as security event.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Version names lie; digest verification and a verified local fallback prevent silent skill drift.

## Concept check
pinning/verification flow; alert fields; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
