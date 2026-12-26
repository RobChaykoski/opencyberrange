# Authenticated Scanning with OpenVAS

**Track:** vm | **Level:** 2 | **Difficulty:** beginner | **Time:** 75 minutes

## Scenario
A synthetic scan console models an OpenVAS/Greenbone authenticated vs unauthenticated scan against a mock host. Compare findings, identify what credentials reveal, and write a scan scope + authorisation note.

## Objective
Explain authenticated scanning value, interpret results, and document scope and credentials handling safely.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /scan/openvas/unauth` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Compare unauth vs auth result counts and severity; (2) Name the OS patch-level finding visible only authenticated; (3) Explain credential risk and least-privilege scan account; (4) Write scope + authorisation statement.

## Hints
- (5m) Compare finding IDs, not just counts
- (25m) Authenticated scans see package versions
- (45m) A scan account needs only the minimum read permissions.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
Authenticated scanning finds what banners hide. Use least-privilege scan accounts, written scope, and treat scan data as sensitive.

## Concept check
scan lifecycle; credential handling; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
