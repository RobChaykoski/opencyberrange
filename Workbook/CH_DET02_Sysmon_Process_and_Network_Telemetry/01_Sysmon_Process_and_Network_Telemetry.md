# Sysmon Process and Network Telemetry

**Track:** detection | **Level:** 1 | **Difficulty:** beginner | **Time:** 120 minutes

## Scenario
An analyst suspects a malicious document opened on `fin-laptop07`. Sysmon events are available for the same window. Reconstruct the process tree, find the outbound connection, and identify the credential-access attempt.

## Objective
Reconstruct an Office-to-PowerShell process tree from Sysmon Event ID 1, correlate Event ID 3 with DNS/TLS flow names, and identify Event ID 10 LSASS access.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /datasets/sysmon.jsonl` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Build parent-child links from Event ID 1; find the `WINWORD.EXE` child chain.
2. Decode the base64 PowerShell command line enough to name the downloaded file.
3. Match Event ID 3 destination IP to a DNS answer in `zeek-dns.jsonl`.
4. Identify Event ID 10 with `TargetImage` ending `lsass.exe` and state why it is credential access.

## Hints
- (5m) Group Event ID 1 by `ParentImage` before reading command lines
- (15m) Event ID 3 `DestinationIp` joins to `zeek-dns.jsonl` `answers`
- (35m) Event ID 10 `GrantedAccess` `0x1010` is a classic LSASS read mask, but cite the event fields.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: process tree, query result, triage note.

Answer these report questions:
- which parent-child edge is the strongest indicator?
- what benign explanation exists for an Office child process?
- which ASR rule would block it?

## Defensive takeaway
Block Office child processes with ASR, enable Script Block Logging, and monitor LSASS opens with non-system callers. Process trees can be spoofed, so corroborate with network and image-load evidence.

## Concept check
Event ID 1/3/10 field cards; process-tree drawing exercise; 3-question quiz on LSASS access masks and parent spoofing.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
