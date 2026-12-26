# Blackout on the Grid (ICS/SCADA substation)

**Track:** cyber-physical | **Level:** 2 | **Difficulty:** intermediate | **Time:** 120 minutes

## Scenario
A simulated substation is overloaded because a rogue PLC routine keeps the cooling loop off. Map the Modbus unit's holding registers and coils, find the rogue write, trip the safety breaker with the correct coil sequence, capture the flag from the HMI diagnostic, and write the rollback/allowlist recommendation.

## Objective
Enumerate a synthetic Modbus process model, distinguish legitimate setpoints from a rogue write, trip the breaker safely, and recommend defensive controls.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Enumerate the Modbus unit: map holding registers (temperature, load, breaker state) and coils (cooling pump, alarm reset, safety trip).
2. Write a register/coil map and identify the value held by the rogue cooling write.
3. Trip the safety breaker with the correct coil sequence (trip → confirm state → reset alarm) without violating interlock.
4. Read the HMI diagnostic flag and write the rollback plus write-allowlist recommendation.

## Hints
- (15m) Read holding registers before writing anything
- (45m) The alarm panel names the interlock order
- (90m) A direct write to the load register is the wrong control — the breaker trip is safe only after confirmation.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: register map, triage note, control rationale, artifact.

Answer these report questions:
- which write caused the overload?
- why is the trip sequence safer than editing load?
- which allowlist would have blocked the rogue write?

## Defensive takeaway
OT safety intercedes before availability. Least-privilege write allowlists, protocol-aware monitoring, and tested manual procedures contain a rogue routine.

## Concept check
Modbus map; safe write procedure; 3-question quiz on interlocks.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
