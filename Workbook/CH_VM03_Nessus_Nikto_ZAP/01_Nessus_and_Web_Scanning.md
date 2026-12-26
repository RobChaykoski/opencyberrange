# Nessus Concepts and Web Scanning with Nikto and ZAP

**Track:** vm | **Level:** 3 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A mock web application serves synthetic headers and an exposed directory listing. Compare a Nikto-style result, a ZAP baseline, and a manual request; decide which is a true finding and write a remediation ticket.

## Objective
Compare scanner evidence, confirm findings manually, and write a defensible remediation ticket with retest criteria.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /web/nikto` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Run the provided mock scanner endpoints and list findings; (2) Confirm the directory listing with a manual HTTP request; (3) Separate informational findings from risk findings; (4) Write ticket with severity, owner, fix, retest.

## Hints
- (5m) Scanner output includes false positives
- (30m) Confirm by direct `curl`
- (55m) A ticket without a retest step is incomplete.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
Scanners are leads, not verdicts. Confirm manually, separate severity from noise, and close the loop with a retest.

## Concept check
scanner comparison; ticket template; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
