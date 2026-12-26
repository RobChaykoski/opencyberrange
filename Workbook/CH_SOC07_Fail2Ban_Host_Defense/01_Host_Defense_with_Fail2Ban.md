# Host Defense with Fail2Ban

**Track:** soc | **Level:** 7 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A synthetic SSH auth log shows a password-spray burst from a synthetic attacker and a legitimate admin failing twice. Configure a Fail2Ban-style jail that blocks the burst, uses a safe bantime/findtime, and whitelists the admin management range.

## Objective
Write a host defense rule with safe thresholds, allowlist, and verification; explain lockout risk.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /auth/ssh.log` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Parse failed logins and identify burst source; (2) Configure jail threshold/findtime/bantime; (3) Allowlist management host; (4) Verify block and that admin path is not blocked.

## Hints
- (5m) Count failures per source and window
- (25m) A one-failure permanent ban locks out users
- (45m) Allowlist should be narrow and logged.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, detection or case update.

Answer these report questions:
- what telemetry supports the decision?
- what is the disposition?
- how would you detect recurrence?

## Defensive takeaway
Automated blocking must protect users too: narrow thresholds, time-boxed bans, logged whitelists, and monitoring for lockout anomalies.

## Concept check
jail settings table; lockout risk; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
