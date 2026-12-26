# Silent Orbit (satellite telemetry / CCSDS)

**Track:** cyber-physical | **Level:** 3 | **Difficulty:** advanced | **Time:** 120 minutes

## Scenario
A virtual ground segment has a command composer, telemetry view, and audit log connected to a simulated flight bus over a virtual CCSDS link. Replay a legitimate command with a stale sequence number, exploit missing command authentication to change the mode or dump a log, then enable signing and an allowlist and prove the replay is rejected.

## Objective
Decode CCSDS telemetry/commands, prove replay and unauthenticated command acceptance, then apply and validate signing + allowlist controls.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /ccsds/telemetry` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Decode CCSDS telemetry; list APID, packet sequence count, and command opcodes.
2. Replay a legitimate command with a stale sequence number; observe acceptance and resulting mode change or log dump.
3. Read the flag from the synthetic telemetry response.
4. Enable command signing and an allowlist in the simulator; resend the replay and prove it is rejected.
5. Record evidence: APID/sequence map, replay command, signed-command rejection.

## Hints
- (15m) Telemetry headers carry APID and sequence; look for a command whose sequence repeats
- (45m) The simulator's ground composer has a signing toggle — enabling it changes the accepted message fields
- (85m) The allowlist is by opcode, not by source address.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, command demonstration, control rationale, artifact.

Answer these report questions:
- which missing field allowed replay?
- what does signing not cover?
- how does the allowlist interact with emergency commands?

## Defensive takeaway
Command signing plus anti-replay state and an opcode allowlist stops stale-command abuse; emergency procedures must be explicit, tested, and logged.

## Concept check
CCSDS header map; replay/signing flow; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
