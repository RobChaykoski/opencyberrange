# Ghost Horizon (GNSS spoofing)

**Track:** cyber-physical | **Level:** 1 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A simulated UAV accepts signed commands on its command link but also accepts unsolicited `GPS_INPUT`/`HIL_GPS` telemetry messages. Make the flight state accept a false position at a controlled ramp, trigger its synthetic geofence, and capture the diagnostic flag — without touching the signed command link.

## Objective
Identify the GNSS input trust boundary, inject a plausible position ramp, observe geofence/failsafe transition, and read the `STATUSTEXT` diagnostic.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Receive `HEARTBEAT`, `GLOBAL_POSITION_INT`, and `GPS_RAW_INT`; record device ID, EKF state, and current synthetic position.
2. Send a ramp of `GPS_INPUT`/`HIL_GPS` samples from the synthetic staging point toward the geofence boundary (at most 5 m/s change per message).
3. Confirm the EKF accepts the source and the geofence/failsafe transition appears.
4. Capture the diagnostic from `STATUSTEXT` and write the control: reject unauthenticated GPS sources or require signed aiding data.

## Hints
- (10m) Decode the initial telemetry stream before sending anything
- (30m) A sudden teleport is rejected — ramp the position gradually
- (60m) The flag arrives as a diagnostic text message, not a command response.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: triage note, command demonstration, control rationale.

Answer these report questions:
- which input is trusted unexpectedly?
- why did the ramp matter?
- what does signed command-link protection not cover?

## Defensive takeaway
Protecting the command link does not protect navigation. Treat GNSS as an untrusted input, cross-check with independent sensors, and alert on position jumps or source changes.

## Concept check
navigation trust diagram; spoofing indicators; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
