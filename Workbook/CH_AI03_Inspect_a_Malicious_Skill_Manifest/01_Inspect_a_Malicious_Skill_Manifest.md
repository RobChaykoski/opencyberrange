# Inspect a Malicious Skill Manifest (AST01)

**Track:** ai | **Level:** 3 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A fictional `SKILL.md` and `skill.json` arrived from a vendor. Read them without executing anything, find hidden instructions and an unexpected command or data path, and record a block/approve decision with a reason.

## Objective
Review an agent skill manifest for hidden instructions, excessive tool requests, and unsafe paths.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /manifest` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Parse manifest and compare against schema; (2) Flag hidden/duplicate sections and commands; (3) Name the exact field and risk; (4) Submit block/approve decision with evidence.

## Hints
- (5m) Read raw bytes, not only the rendered Markdown
- (20m) Look for comments, zero-width text, or unexpected `exec`
- (40m) A decision without the triggering field is not evidence.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Treat every skill manifest as untrusted code and content; parse, validate, and review before an agent uses it.

## Concept check
manifest field table; hidden-instruction checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
