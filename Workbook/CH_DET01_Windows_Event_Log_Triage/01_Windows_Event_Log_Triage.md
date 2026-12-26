# Windows Event Log Triage

**Track:** detection | **Level:** 1 | **Difficulty:** beginner | **Time:** 90 minutes

## Scenario
Trailline's helpdesk reports a suspicious new account on a file server. You are given a 20-minute slice of synthetic Windows Security events from `win-file01`. Decide whether the account creation is malicious, which host and source initiated it, and what happened next.

## Objective
Explain 4624/4625/4688/4720/4672, pivot from the failed-logon cluster to the account and source host, and write a triage note with a decision and confidence.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /datasets/windows-security.jsonl` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Count events by Event ID and time bucket; find the first account-creation event (4720).
2. Trace `SubjectUserName` and `IpAddress` for that creation and the following privileged logon (4672).
3. Correlate process creation (4688) after the new logon and name the suspicious executable path.
4. Write a triage note: decision (true positive / benign), confidence, and the two events that prove it.

## Hints
- (5m) Start with `awk`/Python counts by `EventID`
- (15m) 4720 is the pivot — follow the same account forward in time
- (30m) Compare the source IP and logon type across 4624 and 4672; a successful logon alone is not proof of privilege.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, artifact.

Answer these report questions:
- which event proves persistence?
- what would a false positive look like?
- which control would have blocked the chain?

## Defensive takeaway
Alert on account creation followed by privileged logon from an unexpected host, restrict local administrator rights, and review new service accounts within one business day. Event IDs prove the sequence, not the actor's intent.

## Concept check
4624 vs 4625 vs 4672 table; triage confidence ladder; 3-question quiz on logon types and account creation.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
