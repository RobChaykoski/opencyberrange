# Host Hardening with Lynis

**Track:** vm | **Level:** 7 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
A Linux hardening audit snapshot (synthetic Lynis-style output) shows a low hardening index driven by SSH root login, empty password auth, and world-writable web directories. Apply the config changes in the lab target, rerun the audit, and show the index improvement.

## Objective
Interpret hardening audit findings, apply safe fixes, and prove improvement with a second audit.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /lynis/before` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Identify the top three findings driving the index; (2) Apply the allowed hardening changes; (3) Rerun audit and compare; (4) Explain one change that could break operations.

## Hints
- (5m) Sort findings by warning severity
- (25m) SSH root login and password auth are top fixes
- (50m) A hardening change without a rollback plan is risky.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
Hardening scores are guides, not goals. Fix the risks that matter, keep a console path, and measure before and after.

## Concept check
audit finding-to-fix table; change safety; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
