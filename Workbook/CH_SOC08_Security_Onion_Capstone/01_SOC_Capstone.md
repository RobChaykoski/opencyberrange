# Security Onion Capstone

**Track:** soc | **Level:** 8 | **Difficulty:** advanced | **Time:** 150 minutes

## Scenario
One synthetic multi-source intrusion: endpoint, Zeek, Suricata, and Wazuh alerts from one host. Run the SOC loop from alert to case to detection update to lessons learned. Security Onion is modelled by a local simulator; the optional real profile is out of scope for small hosts.

## Objective
Correlate multi-source evidence, document an incident case, improve a detection rule, and brief stakeholders.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Triage and correlate; (2) Build timeline with UIDs/event IDs; (3) Contain (revoke user, isolate host simulation); (4) Update one detection rule; (5) Write executive summary + lessons learned.

## Hints
- (20m) Start from the alert with the strongest confidence
- (60m) The timeline needs at least four sources
- (110m) Lessons learned must name one control gap.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
A SOC succeeds when alert, case, detection, and communication form one evidence-backed loop.

## Platform Engineering (`platform`)

## Concept check
case template; executive summary checklist; 5-question concept check.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
