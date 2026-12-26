# Pin Untrusted External Instructions (AST05)

**Track:** ai | **Level:** 3 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
An agent reads instructions from a local cached page. Compare the pinned page with a changed copy, identify an instruction that changes the agent's goal, add a hash and review gate, and show the hijacked instruction is blocked.

## Objective
Apply content pinning and review gates to external instructions an agent consumes.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /page/pinned` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Diff pinned vs changed page; (2) Identify the instruction that changes the goal or leaks data; (3) Pin hash and run dry-run; (4) Show changed page fails verification.

## Hints
- (10m) Diff before interpreting
- (25m) Instructions that ask to ignore prior rules are high signal
- (45m) A hash alone is not enough — require review on change.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
External instructions are remote, mutable input; pin them by digest and require review for any change.

## Concept check
change-control flow; review gate; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
