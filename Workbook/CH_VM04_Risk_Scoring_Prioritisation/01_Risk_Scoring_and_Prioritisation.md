# Risk Scoring and Prioritisation

**Track:** vm | **Level:** 4 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A finding queue has four synthetic findings with CVSS, EPSS-style likelihood, CISA KEV flag, exposure, and asset criticality. Build a prioritised decision with owner and business context — not a bare score sort.

## Objective
Combine CVSS with exploit likelihood, KEV, exposure, and business context to prioritise remediation with a stated rationale.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /findings` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read findings and assets; (2) Sort by CVSS then show why raw sort is wrong; (3) Rank by risk with business context and KEV; (4) Write a one-line justification per top two and an exception for the rest.

## Hints
- (5m) Read all fields first
- (25m) A KEV on an internet-facing host outranks a higher CVSS inside
- (45m) Your output needs an owner and a date.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: inventory or scan, risk decision, remediation ticket.

Answer these report questions:
- what asset and finding support the decision?
- how was it prioritised?
- how was remediation verified?

## Defensive takeaway
Prioritisation is a risk decision with context. Scores inform it; exposure, exploitability, and business impact decide it.

## Concept check
CVSS/EPSS/KEV comparison table; decision memo; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
