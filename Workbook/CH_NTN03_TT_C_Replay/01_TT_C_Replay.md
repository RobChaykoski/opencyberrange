# TT&C Replay — One Command Accepted Twice

**Track:** ntn | **Level:** 2 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
A ground-station operator sent one legitimate mode change. Telemetry shows the bus applied the change twice. You have the command capture and the bus command log; prove the replay and design a nonce/window control, including its failure modes.

## Objective
Demonstrate an accepted replayed command, explain nonce and validity-window controls, and state what each control does not cover.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /telemetry` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Decode the two identical command packets and identify the missing sequence/nonce field.
2. Show that both commands were accepted and correlate the second with a telemetry state change.
3. Propose a nonce + timestamp window scheme; state clock-drift and replay-cache limits.
4. Submit the replay interval and control design.

## Hints
- (5m) Compare packet bytes and timestamps
- (15m) The command log includes accepted/denied reason codes
- (30m) A timestamp window alone fails with clock skew — the nonce cache is the backstop.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: capture, triage note, control rationale.

Answer these report questions:
- which field would have stopped the replay?
- what happens if the ground clock jumps?
- which log proves the second acceptance?

## Defensive takeaway
Authentication alone does not prevent replay. Bind commands to a unique nonce and a short validity window, keep a replay cache at the receiver, and monitor duplicate command IDs as an alert, not just a rejection.

## Concept check
nonce/window state machine; failure-mode table (clock skew, cache loss, retransmit); 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
