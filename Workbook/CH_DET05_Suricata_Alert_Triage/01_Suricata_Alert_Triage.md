# Suricata Alert Triage

**Track:** detection | **Level:** 2 | **Difficulty:** intermediate | **Time:** 120 minutes

## Scenario
The SOC queue has three Suricata alerts for the same window: an HTTP encoded POST, a broad port scan signature, and a policy notice. Triage each using flow context and endpoint evidence.

## Objective
Separate a true positive from a noisy signature using context, map an alert to its underlying flow and host evidence, and record disposition, severity, and escalation decision.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Parse `eve.json` `event_type: alert` entries; list signature, severity, src/dst, and timestamp.
2. Match the HTTP encoded POST alert to the `zeek-http.jsonl` session and a host process.
3. Classify the port-scan signature as true positive, noisy false positive, or test traffic with reasons.
4. Complete a triage ticket: disposition, severity, owner, escalation yes/no, and next evidence.

## Hints
- (10m) Suricata severity is a starting point, not a verdict
- (25m) Correlate `flow_id` or the five-tuple with Zeek `uid`
- (50m) A scan alert from an authorised vulnerability scanner still needs an owner and ticket.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, query result, artifact.

Answer these report questions:
- which alert is the strongest true positive?
- what benign explanation could clear the scan alert?
- what detection content would reduce noise?

## Defensive takeaway
A signature says "something matched"; a triage decision needs asset criticality, actor identity, and endpoint/network corroboration. Record the disposition even when you close an alert.

## Concept check
alert fields; disposition matrix; 3-question quiz on severity vs confidence.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
