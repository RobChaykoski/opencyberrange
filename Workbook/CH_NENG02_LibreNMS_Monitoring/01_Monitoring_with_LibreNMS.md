# Monitoring with LibreNMS

**Track:** neteng | **Level:** 2 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A mock LibreNMS poller shows interface counters and alerts. One uplink is flapping below the configured alert threshold. Adjust the rule, verify the alert fires, and document the SNMP polling security note (SNMPv3, ACL).

## Objective
Interpret SNMP polling data, tune an alert, and secure the polling path.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /librenms/device/sw-core` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read counters/events; (2) Find the flap; (3) Adjust threshold and verify alert; (4) Write SNMPv3/ACL recommendation.

## Hints
- (5m) Look at link transition count
- (20m) Threshold must cover the flap window
- (40m) SNMPv1/v2c communities are shared secrets in cleartext.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Monitoring is detection for infrastructure; tune thresholds to operational history and run SNMPv3 with least-privilege ACLs.

## Concept check
polling flow; SNMP security; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
