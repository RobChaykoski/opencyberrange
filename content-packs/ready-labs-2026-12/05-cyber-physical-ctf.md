# Cyber-physical CTF pack — CTF-format lab content

Source: `docs/CYBER-PHYSICAL-CTF-PACK.md`. Fully virtual: no SDR, USB-CAN
adapter, physical PLC, drone, satellite dish, or radio transmission. Proposed
track slug `cyber-physical`; public CTF templates use `<flag_n>`, the platform
lab definition carries the `OCR{...}` value. Synthetic range points
`10.0000, 20.0000` and `11.0000, 21.0000` only.

## `cyber-physical-1-1-ghost-horizon`

**Title:** Ghost Horizon (GNSS spoofing) · **Track/Level:** cyber-physical / 1 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 300 · **Prerequisites:** `network-0-1-ping-basics`
**Flag:** `OCR{ramped_gps_input_triggers_synthetic_geofence}`
**Scenario:** A simulated UAV accepts signed commands on its command link but also accepts unsolicited `GPS_INPUT`/`HIL_GPS` telemetry messages. Make the flight state accept a false position at a controlled ramp, trigger its synthetic geofence, and capture the diagnostic flag — without touching the signed command link.
**Objective:** Identify the GNSS input trust boundary, inject a plausible position ramp, observe geofence/failsafe transition, and read the `STATUSTEXT` diagnostic.
**Environment:** `uav-sim:14550/udp` MAVLink UDP endpoint; `ground:8080` helper serving message captures and a validation API; tools `python3` with a local MAVLink-protocol helper or raw UDP examples. No RF, no real GNSS.
**Tasks:**
1. Receive `HEARTBEAT`, `GLOBAL_POSITION_INT`, and `GPS_RAW_INT`; record device ID, EKF state, and current synthetic position.
2. Send a ramp of `GPS_INPUT`/`HIL_GPS` samples from the synthetic staging point toward the geofence boundary (at most 5 m/s change per message).
3. Confirm the EKF accepts the source and the geofence/failsafe transition appears.
4. Capture the diagnostic from `STATUSTEXT` and write the control: reject unauthenticated GPS sources or require signed aiding data.
**Hints:** (10m) Decode the initial telemetry stream before sending anything; (30m) A sudden teleport is rejected — ramp the position gradually; (60m) The flag arrives as a diagnostic text message, not a command response.
**Test steps:**
- `MAVLink telemetry stream is live` — `python3 -c "..."` UDP listener reads HEARTBEAT and prints `heartbeat` → expect `heartbeat`.
- `Geofence transitions under ramped injection` — Python sends 20 ramp samples and reads state → expect `geofence_breach`.
- `Diagnostic carries the lab flag` — Python reads `STATUSTEXT` → expect prefix `OCR{`.
- `Flag endpoint accepts event` — post geofence event to lab endpoint → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `command_demonstration`, `control_rationale`. Report questions: which input is trusted unexpectedly, why did the ramp matter, and what does signed command-link protection not cover?
**Alignment:** competencies `NTN-001`, `NTN-003`, `NTN-004`, `NET-031`; NICE `PD-WRL-001`, `IO-WRL-004`, `DD-WRL-009`; ATT&CK `T0855`, `T0836`, `T1557`; category `space`.
**Workbook / quiz:** chapter "Ghost Horizon": navigation trust diagram; spoofing indicators; 3-question quiz.
**Instructor key:** Unsigned `GPS_INPUT` source is accepted; a gradual ramp crosses the geofence boundary within the EKF gates and emits `STATUSTEXT` with the flag. Control: reject GPS inputs without an authenticated aiding source or cross-check with inertial/geofence plausibility.
**Defensive takeaway:** Protecting the command link does not protect navigation. Treat GNSS as an untrusted input, cross-check with independent sensors, and alert on position jumps or source changes.

## `cyber-physical-2-1-blackout-on-the-grid`

**Title:** Blackout on the Grid (ICS/SCADA substation) · **Track/Level:** cyber-physical / 2 · **Difficulty:** intermediate · **Minutes:** 120 · **Points:** 400 · **Prerequisites:** `ot-1-1-modbus-register-analysis`
**Flag:** `OCR{breaker_trip_coil_sequence_and_hmi_diagnostic}`
**Scenario:** A simulated substation is overloaded because a rogue PLC routine keeps the cooling loop off. Map the Modbus unit's holding registers and coils, find the rogue write, trip the safety breaker with the correct coil sequence, capture the flag from the HMI diagnostic, and write the rollback/allowlist recommendation.
**Objective:** Enumerate a synthetic Modbus process model, distinguish legitimate setpoints from a rogue write, trip the breaker safely, and recommend defensive controls.
**Environment:** `plc-sim:502` (Modbus/TCP simulator with synthetic holding registers/coils), `hmi:8080` read-only dashboard and alarm panel. Synthetic process model only; no real PLC.
**Tasks:**
1. Enumerate the Modbus unit: map holding registers (temperature, load, breaker state) and coils (cooling pump, alarm reset, safety trip).
2. Write a register/coil map and identify the value held by the rogue cooling write.
3. Trip the safety breaker with the correct coil sequence (trip → confirm state → reset alarm) without violating interlock.
4. Read the HMI diagnostic flag and write the rollback plus write-allowlist recommendation.
**Hints:** (15m) Read holding registers before writing anything; (45m) The alarm panel names the interlock order; (90m) A direct write to the load register is the wrong control — the breaker trip is safe only after confirmation.
**Test steps:**
- `Modbus simulator is reachable` — Python socket reads unit ID and holding register block → expect `modbus_ok`.
- `Rogue cooling write is observable` — Python reads coil 2 and prints off → expect `cooling_off`.
- `Breaker trip sequence succeeds` — Python writes the documented coil sequence and confirms breaker state → expect `breaker_tripped`.
- `HMI diagnostic returns flag` — GET `http://{target.hmi}:8080/diagnostics` → expect `OCR{`.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `register_map`, `triage_note`, `control_rationale`, `artifact`. Report questions: which write caused the overload, why is the trip sequence safer than editing load, and which allowlist would have blocked the rogue write?
**Alignment:** competencies `OT-001`, `OT-002`, `OT-003`, `OT-006`, `OT-009`; NICE `DD-WRL-009`, `PD-WRL-004`, `PD-WRL-001`; ATT&CK `T0836`, `T0855`, `T0843`; category `ot`.
**Workbook / quiz:** chapter "Blackout on the Grid": Modbus map; safe write procedure; 3-question quiz on interlocks.
**Instructor key:** Rogue write clears coil 2 (cooling pump) at register 40011 while load rises; trip coil 5, confirm breaker register 40020=0, reset alarm coil 6; HMI diagnostic returns flag. Allowlist should restrict function codes and coil ranges to SCADA host.
**Defensive takeaway:** OT safety intercedes before availability. Least-privilege write allowlists, protocol-aware monitoring, and tested manual procedures contain a rogue routine.

## `cyber-physical-3-1-silent-orbit`

**Title:** Silent Orbit (satellite telemetry / CCSDS) · **Track/Level:** cyber-physical / 3 · **Difficulty:** advanced · **Minutes:** 120 · **Points:** 300 · **Prerequisites:** `ntn-1-1-bus-telemetry-and-commands`
**Flag:** `OCR{ccsds_replay_stale_sequence_changes_mode}`
**Scenario:** A virtual ground segment has a command composer, telemetry view, and audit log connected to a simulated flight bus over a virtual CCSDS link. Replay a legitimate command with a stale sequence number, exploit missing command authentication to change the mode or dump a log, then enable signing and an allowlist and prove the replay is rejected.
**Objective:** Decode CCSDS telemetry/commands, prove replay and unauthenticated command acceptance, then apply and validate signing + allowlist controls.
**Environment:** `ground:8080` (`/ccsds/telemetry`, `/ccsds/commands`, `/ccsds/send`, `/ccsds/audit`), `flight-sim:8888` virtual link. No SDR or live downlink; synthetic APID/sequence only.
**Tasks:**
1. Decode CCSDS telemetry; list APID, packet sequence count, and command opcodes.
2. Replay a legitimate command with a stale sequence number; observe acceptance and resulting mode change or log dump.
3. Read the flag from the synthetic telemetry response.
4. Enable command signing and an allowlist in the simulator; resend the replay and prove it is rejected.
5. Record evidence: APID/sequence map, replay command, signed-command rejection.
**Hints:** (15m) Telemetry headers carry APID and sequence; look for a command whose sequence repeats; (45m) The simulator's ground composer has a signing toggle — enabling it changes the accepted message fields; (85m) The allowlist is by opcode, not by source address.
**Test steps:**
- `CCSDS telemetry decodes` — `curl -fsS http://{target.ground}:8080/ccsds/telemetry` → expect JSON with `apid`, `seq`, `telemetry`.
- `Stale-sequence replay accepted` — POST to `/ccsds/send` with captured command → expect `accepted`.
- `Signed command blocks replay` — enable signing + allowlist via simulator fixture, POST replay → expect `rejected`.
- `Telemetry response contains flag` — Python reads telemetry → expect `OCR{`.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `command_demonstration`, `control_rationale`, `artifact`. Report questions: which missing field allowed replay, what does signing not cover, and how does the allowlist interact with emergency commands?
**Alignment:** competencies `NTN-003`, `NTN-004`, `NTN-005`, `NET-031`, `TH-005`; NICE `PD-WRL-001`, `IO-WRL-004`, `DD-WRL-009`; ATT&CK `T0855`, `T0836`, `T1557`; category `space`.
**Workbook / quiz:** chapter "Silent Orbit": CCSDS header map; replay/signing flow; 3-question quiz.
**Instructor key:** Command `0x22` (mode change) accepted twice with sequence 100; enable HMAC signing with per-command nonce and opcode allowlist `0x01,0x10,0x22`, replay returns `rejected` with signature/sequence error. Allowlist must keep an authorised emergency path.
**Defensive takeaway:** Command signing plus anti-replay state and an opcode allowlist stops stale-command abuse; emergency procedures must be explicit, tested, and logged.
