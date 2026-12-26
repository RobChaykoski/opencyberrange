# Endpoint and Vulnerability Detection with Wazuh

**Track:** soc | **Level:** 4 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A simulated Wazuh manager receives File Integrity Monitoring and vulnerability-detector events for a synthetic Linux server. Tune a rule to fire on a critical config change without false alarms from a package update, and record a finding.

## Objective
Interpret Wazuh FIM/vulnerability events, write a rule, and triage a finding.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /wazuh/alerts` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Identify critical FIM change; (2) Write a rule excluding package-update noise; (3) Match a vulnerability finding to asset criticality; (4) Write disposition.

## Hints
- (10m) Compare path and checksum fields
- (35m) Package updates touch `/usr` not `/etc/ssh`
- (65m) Vulnerability detector match needs CVSS + asset context.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Endpoint detection needs file path, user, process, and time context; tune rules against known operational noise.

## Concept check
FIM/decoder/rule model; triage ticket; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
