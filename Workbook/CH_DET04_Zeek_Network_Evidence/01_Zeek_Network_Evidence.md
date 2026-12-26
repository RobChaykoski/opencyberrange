# Zeek Network Evidence

**Track:** detection | **Level:** 2 | **Difficulty:** intermediate | **Time:** 150 minutes

## Scenario
A workstation is beaconing to a domain that resolves normally for everyone else, but one label is unusually long and repeated. Use Zeek `conn`, `dns`, and `http` logs to build a baseline and identify the tunnel.

## Objective
Build a baseline from Zeek conn and DNS logs, identify a long-label TXT query consistent with DNS tunnelling, and correlate the DNS answer, HTTP POST, and host process evidence.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Compute query length and subdomain cardinality per host; find the outlier.
2. Correlate the suspicious `query` with its `answers` and the subsequent HTTP POST `uri` and `host`.
3. Find the host process that initiated the connection in `sysmon.jsonl`.
4. Write a network evidence note: baseline, anomaly, confidence, and a detection rule idea.

## Hints
- (10m) Sort DNS queries by `query` length; a single long label is the lead
- (30m) Join `zeek-dns.jsonl` `answers` to `zeek-conn.jsonl` `id.resp_h`
- (60m) The HTTP POST path carries the same encoded identifier as the TXT query — compare the strings.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, artifact.

Answer these report questions:
- what makes this different from normal TXT use?
- what part of the exchange would you block first?
- what does the capture not prove?

## Defensive takeaway
Resolver logging plus Zeek DNS gives the earliest evidence of tunnelling; block at egress with an allowlist, but keep baselines per host because DNS is also a legitimate tool.

## Concept check
conn/DNS/HTTP field map; baseline metric table; 3-question quiz on tunnel indicators.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
