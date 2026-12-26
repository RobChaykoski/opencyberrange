# Alert Triage and Case Management

**Track:** soc | **Level:** 5 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
Three alerts arrive for one incident: a blocked malware download, a suspicious login, and a scanner finding. Triage each into a case with severity, owner, escalation, and evidence links.

## Objective
Run a consistent triage workflow and produce an auditable case record.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /queue` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read alerts; (2) Assign severity and owner; (3) Escalate the correlated cluster, close noise with reason; (4) Attach evidence and confidence to the case.

## Hints
- (5m) Correlate by host/user before deciding
- (25m) Closing as benign requires evidence
- (45m) Case notes need next action and owner.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Triage is a repeatable decision process; every closure or escalation needs a reason and an owner.

## Concept check
triage matrix; case note template; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
