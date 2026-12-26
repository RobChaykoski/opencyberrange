# Network Metadata and Hunting with Zeek

**Track:** soc | **Level:** 3 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
Using Zeek conn/DNS/HTTP logs, find the DNS tunnel, join it to the HTTP session by IP and timing, and name the host that originated it.

## Objective
Hunt through metadata, build a session chain, and document evidence with Zeek UIDs.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /hunt/check` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Find long-label DNS queries; (2) Join to HTTP POST by IP/time; (3) Identify source host from Sysmon fixture; (4) Write a hunt note citing UIDs.

## Hints
- (10m) Query length distribution
- (35m) Join on IP, not on hostname
- (65m) Cite original UIDs so the result is reproducible.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Network metadata is durable evidence; join UIDs and times to tell the story.

## Concept check
Zeek UID map; evidence note; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
