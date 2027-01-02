# WAF1 - BunkerWeb Edge Baseline and Log Triage

**Track:** web | **Level:** 13 | **Difficulty:** beginner | **Time:** 60 minutes

## Scenario
A training range is evaluating a BunkerWeb edge in front of its learning platform. The edge is running with platform-compatible settings and a detect-only ModSecurity baseline. Read the settings and synthetic transactions, identify the false-positive candidate, and record the active rule-engine mode before recommending any blocking change.

## Objective
Read a BunkerWeb edge baseline and synthetic ModSecurity CRS transactions, and identify the active rule-engine mode before promoting enforcement.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` - case brief, tasks, and report questions.
- `GET /api/evidence` - the synthetic evidence dossier with a case marker.
- `GET /api/bunkerweb/settings` - the edge settings baseline.
- `GET /api/bunkerweb/transactions` - synthetic ModSecurity CRS transactions.
- `POST /flag` - submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Read the edge settings and explain the reverse-proxy, WebSocket, buffering, upload, and HTTP-method values.
2. Inspect the three transactions and classify each as normal platform traffic, scanner noise, or a false-positive candidate.
3. Decide whether detect or block mode is safe while learner answers can contain SQL-like or script-like text.
4. Record the active ModSecurity rule-engine value as the evidence marker and write the tuning note.

## Hints
- (5m) Read the rule-engine setting in the settings endpoint.
- (20m) Compare the learner answer transaction with the scanner transaction; a rule match is evidence, not proof of an attack.
- (45m) The edge should log before it blocks; the marker is the active rule-engine value.

## What success looks like
Submit the graded flag on the exercise page and record an analyst finding. State the active rule-engine mode, one normal workflow the edge must preserve, one false-positive candidate, and the verification you would run before switching to block mode.

Answer these report questions:
- Which setting controls whether ModSecurity blocks or only logs a match?
- Which lab workflow would break if HTTP methods or body size were left at the wrong default?
- Which transaction is a false-positive candidate, and what evidence supports that conclusion?
- What would you verify before switching the edge to blocking mode?

## Defensive takeaway
Start a WAF edge in detect mode, keep the platform HTTP methods, WebSocket, buffering, and upload settings compatible, and review false positives before enforcing blocks.
