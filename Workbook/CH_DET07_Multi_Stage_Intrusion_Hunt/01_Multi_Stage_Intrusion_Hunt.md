# Capstone — Multi-Stage Intrusion Hunt

**Track:** detection | **Level:** 3 | **Difficulty:** advanced | **Time:** 240 minutes

## Scenario
Trailline's SOC has one week of synthetic telemetry across Windows Security, Sysmon, Zeek, Suricata, and OpenSearch after a suspected intrusion. Build a hypothesis, select the minimum telemetry, and produce one timeline, a detection rule, and an incident note for the response lead.

## Objective
Correlate Windows, Sysmon, Zeek, Suricata, and SIEM evidence into one timeline; write a detection rule and an incident note with containment and recovery recommendations.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /datasets/` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. State a hypothesis and the telemetry you will not collect (privacy minimisation).
2. Build a single timeline: initial access, execution, discovery, credential access, exfiltration attempt, response.
3. Cite one event from each data source; explain any gap in the chain.
4. Write a Sigma or KQL rule for the earliest reliable behaviour with false-positive notes.
5. Write an incident note: severity, scope, containment first action, recovery check, and residual risk.

## Hints
- (20m) Start at the earliest DNS or authentication anomaly, not the loudest alert
- (60m) The timeline must show timestamps in UTC and cite `source:event_id`
- (120m) Do not include every event — justify why the chosen minimum telemetry answers the question.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, detection rule, triage note, artifact.

Answer these report questions:
- what evidence would change your conclusion?
- what did you choose not to collect and why?
- which containment could disrupt the business?

## Defensive takeaway
A hunt is judged by the decision it supports and the evidence it can defend, not by how many alerts it reads. Containment without scope and recovery criteria is guesswork.

## Concept check
incident note template; timeline table; 5-question capstone concept check (not a multiple-choice grade).

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
