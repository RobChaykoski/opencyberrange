# Skill Inventory and Approval (AST09)

**Track:** ai | **Level:** 5 | **Difficulty:** beginner | **Time:** 45 minutes

## Scenario
Build an inventory of fictional skills with owners, review dates, approval state, and a revocation path. Record one approval and one revocation decision with audit events.

## Objective
Govern agent skills through an owned, reviewed, revocable inventory.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /inventory` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Enrich inventory rows with owner/criticality/review date; (2) Approve one skill with evidence; (3) Revoke one skill and confirm access removed; (4) Show audit events recorded.

## Hints
- (5m) Every skill needs an owner
- (20m) Approval without review date expires
- (35m) Revocation must be effective, not just a status flag.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
If it is not inventoried, owned, reviewed, and revocable, it should not be allowed to act as an agent skill.

## Concept check
governance fields; revocation runbook; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
