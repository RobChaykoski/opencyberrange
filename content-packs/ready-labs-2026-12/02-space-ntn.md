# Non-terrestrial systems (Space / NTN) track — CTF-format lab content

Source specification: `docs/TRACK-NON-TERRESTRIAL-SECURITY.md`. The first lab,
`ntn-1-1-bus-telemetry-and-commands`, already ships under `platform/labs/Space/`
and is the format reference. All seven labs below are deterministic, simulated,
offline, and use synthetic range coordinates and identifiers only. Track slug
`ntn`; category `space`; primary competency domain `NTN`.

## `ntn-1-2-housekeeping-integrity`

**Title:** Housekeeping Integrity — Telemetry That Lies · **Track/Level:** ntn / 1 · **Difficulty:** beginner · **Minutes:** 45 · **Points:** 200 · **Prerequisites:** `ntn-1-1-bus-telemetry-and-commands`
**Flag:** `OCR{archive_field_rewritten_between_bus_and_ground}`
**Scenario:** Orbital Relay's ground archive holds yesterday's housekeeping snapshot, but the bus replayed the same window from seed. One field in the archive differs from the authentic bus copy. Find the discontinuity and prove which copy is authentic.
**Objective:** Compare a signed/streamed bus telemetry copy with the ground archive, detecting and proving a single rewritten field.
**Environment:** `bus:8080` serves `/telemetry?window=1440` (authentic stream) and `/telemetry/digest` (per-field SHA-256 manifest); `archive:8080` serves `/archive/housekeeping` (ground snapshot). No RF or live spacecraft.
**Tasks:**
1. Fetch both telemetry windows and identify differing fields and timestamps.
2. Verify the bus digest against the replayed stream; determine whether the bus copy is internally consistent.
3. Name the rewritten field, the earliest anomalous sample, and the algorithm that proves the archive copy is not authentic.
4. State one ground-segment control that would have prevented silent archive rewriting.
**Hints:** (5m) Diff field names and sample values before reading policy notes; (15m) A hash manifest over each field's series gives a provenance anchor; (25m) The archive's value is plausible but discontinuous at the boundary sample.
**Test steps:**
- `Bus telemetry window is served` — `curl -fsS http://{target.bus}:8080/telemetry?window=1440 | python3 -c "import sys,json;print(len(json.load(sys.stdin)))"` → expect > 100.
- `Archive and bus disagreement exists` — Python compare prints the changed field count → expect `1`.
- `Bus digest validates authentic copy` — Python recompute checks field series digest → expect `digest_ok`.
- `Flag endpoint accepts field name` — post `{field}` to `/flag` → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `artifact`, `control_rationale`. Report questions: which copy is authentic and why, what does a matching hash not prove, and what ground-segment control prevents archive rewriting?
**Alignment:** competencies `NTN-001`, `NTN-002`, `NTN-005`, `FOR-001`; NICE `PD-WRL-001`, `IO-WRL-004`, `IO-WRL-002`; ATT&CK `T1565.001`, `T0836`; category `space`.
**Workbook / quiz:** chapter "Housekeeping Integrity": provenance chain diagram; observation vs interpretation table; 3-question quiz on trusted timestamps.
**Instructor key:** Field `battery_voltage` in the archive changes at sample 721 with a step that violates the bus digest; recomputing `sha256(field + ":" + json.dumps(values))` matches the bus stream. The archive lacks a signed provenance envelope.
**Defensive takeaway:** Store housekeeping with a signed or hash-chained digest at the point of collection. A mutable archive is evidence you cannot defend; a hash proves consistency, not that the original sensor was honest.

## `ntn-2-1-ttc-replay`

**Title:** TT&C Replay — One Command Accepted Twice · **Track/Level:** ntn / 2 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 350 · **Prerequisites:** `ntn-1-1-bus-telemetry-and-commands`
**Flag:** `OCR{replay_window_and_nonce_missing}`
**Scenario:** A ground-station operator sent one legitimate mode change. Telemetry shows the bus applied the change twice. You have the command capture and the bus command log; prove the replay and design a nonce/window control, including its failure modes.
**Objective:** Demonstrate an accepted replayed command, explain nonce and validity-window controls, and state what each control does not cover.
**Environment:** `bus:8080` (`/telemetry`, `/commands/log`, `/command`), `ground:8080` (`/capture` with synthetic TT&C packets and ground station clock).
**Tasks:**
1. Decode the two identical command packets and identify the missing sequence/nonce field.
2. Show that both commands were accepted and correlate the second with a telemetry state change.
3. Propose a nonce + timestamp window scheme; state clock-drift and replay-cache limits.
4. Submit the replay interval and control design.
**Hints:** (5m) Compare packet bytes and timestamps; (15m) The command log includes accepted/denied reason codes; (30m) A timestamp window alone fails with clock skew — the nonce cache is the backstop.
**Test steps:**
- `Ground capture is available` — `curl -fsS http://{target.ground}:8080/capture` → expect two identical payload digests.
- `Bus accepted command twice` — Python counts accepted commands in `/commands/log` → expect `2`.
- `Replay applies state change` — Python reads telemetry mode history → expect two transitions.
- `Flag endpoint accepts nonce design` — post `{nonce, window}` summary → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `capture`, `triage_note`, `control_rationale`. Report questions: which field would have stopped the replay, what happens if the ground clock jumps, and which log proves the second acceptance?
**Alignment:** competencies `NTN-003`, `NTN-004`, `NTN-005`, `NET-031`; NICE `PD-WRL-001`, `IO-WRL-005`, `IO-WRL-004`; ATT&CK `T0855`, `T0836`, `T1557`; category `space`.
**Workbook / quiz:** chapter "TT&C Replay": nonce/window state machine; failure-mode table (clock skew, cache loss, retransmit); 3-question quiz.
**Instructor key:** Both packets carry sequence `0042` with no nonce and an identical HMAC-free header; `/commands/log` shows two `accepted` entries 38 seconds apart. A nonce cache keyed by command id with a bounded timestamp window blocks the second; expiry/clock skew requires a grace window and audit alert.
**Defensive takeaway:** Authentication alone does not prevent replay. Bind commands to a unique nonce and a short validity window, keep a replay cache at the receiver, and monitor duplicate command IDs as an alert, not just a rejection.

## `ntn-2-2-ground-segment-authorisation`

**Title:** Ground-Segment Authorisation — Policy vs Behaviour · **Track/Level:** ntn / 2 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 350 · **Prerequisites:** `ntn-1-1-bus-telemetry-and-commands`
**Flag:** `OCR{operator_role_reached_engineering_command}`
**Scenario:** Orbital Relay's ground policy says only the engineering role may issue `set_mode`, and only the flight director may issue `safe_mode`. A capture shows an operator account reaching a command its role should not hold. Prove the gap from the ground log and fix the authorisation rule.
**Objective:** Compare stated role policy with actual command authorisation, identify the missing check, and propose enforcement with audit evidence.
**Environment:** `ground:8080` serves `/roles/policy`, `/audit/command-log`, and `/commands` (synthetic only). `bus:8080` serves telemetry state.
**Tasks:**
1. Read the policy matrix and map each role to allowed commands.
2. Find audit rows where the acting role was not allowed the command; correlate with accepted count.
3. Identify the enforcement point where the check was skipped (UI-only vs server-side).
4. Write a least-privilege authorisation fix and one audit alert.
**Hints:** (5m) Compare `role` and `command` columns against the policy table; (20m) The UI hid the button but the API accepted the request; (35m) Check whether the audit log records both the requested and effective role.
**Test steps:**
- `Policy and audit log are served` — `curl -fsS http://{target.ground}:8080/roles/policy` → expect HTTP 200 and at least three roles.
- `Unauthorised command accepted` — Python compares audit rows to policy matrix → expect one violation row.
- `Bus state changed after unauthorised command` — Python reads telemetry mode transition → expect `safe`.
- `Flag endpoint accepts role/command pair` — post pair → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: where should authorisation be enforced, what evidence proves it happened, and how would you alert on future violations?
**Alignment:** competencies `NTN-003`, `NTN-005`, `WIN-012`, `PROF-003`; NICE `PD-WRL-001`, `IO-WRL-005`, `IO-WRL-006`; ATT&CK `T1078`, `T1548`, `T0855`; category `space`.
**Workbook / quiz:** chapter "Ground-Segment Authorisation": role-command matrix; enforcement-point diagram; 3-question quiz on client-side checks.
**Instructor key:** Audit row 17: operator `ops2` issued `safe_mode` via API; UI-only gating hid the button. Fix: server-side role-to-command allowlist, deny-by-default, log both requested and effective role, alert on violations.
**Defensive takeaway:** A hidden button is not authorisation. Enforce role-to-command policy on the server, deny by default, and log the identity and role of every command attempt.

## `ntn-3-1-ntn-access-handover`

**Title:** NTN Access Handover — Trusting an Unverified Neighbour · **Track/Level:** ntn / 3 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 400 · **Prerequisites:** `ntn-2-1-ttc-replay`, `ntn-2-2-ground-segment-authorisation`
**Flag:** `OCR{unverified_neighbour_handover_accepted}`
**Scenario:** A simulated satellite-5G access node hands a session to a neighbour cell. The handover policy trusts a neighbour list entry without verifying its identity evidence. Model the trust decision, show the abuse, and state the control and its cost.
**Objective:** Model a handover trust decision, identify the missing neighbour verification, prove the accepted handover, and state a control with operational cost.
**Environment:** `access:8080` serves `/neighbours`, `/handover/policy`, `/handover/request`, and `/session/log`. All identifiers synthetic (`sat-5g-a`, `sat-5g-b`, `plmn 001-099`).
**Tasks:**
1. Read the neighbour list and the handover policy; list the evidence the policy requires for a neighbour.
2. Submit a handover request claiming the unverified neighbour identity; record the response.
3. Show the session log accepts the handover and what the attacker gains (session continuity vs data).
4. Propose mutual authentication, signed neighbour records, or an allowlist, and state the availability cost.
**Hints:** (5m) Compare policy fields with neighbour fields; (20m) The request accepts a caller-supplied neighbour ID; (45m) A control that blocks all handovers is not acceptable — explain the fallback cost.
**Test steps:**
- `Neighbour list and policy load` — `curl -fsS http://{target.access}:8080/neighbours` → expect at least two neighbours.
- `Policy requires identity evidence` — Python reads policy and prints required fields → expect `identity_evidence`.
- `Unverified handover accepted` — POST `/handover/request` with unverified ID returns accepted → expect `accepted`.
- `Flag endpoint accepts control tuple` — post neighbour/control summary → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `artifact`, `control_rationale`. Report questions: what evidence should the neighbour present, what is the availability cost of the control, and which log detects an unverified handover?
**Alignment:** competencies `NTN-005`, `NET-015`, `NET-021`, `PROF-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `IO-WRL-005`; ATT&CK `T1557`, `T1078`, `T1021`; category `space`.
**Workbook / quiz:** chapter "NTN Access Handover": trust decision table; cost/availability trade-off; 3-question quiz.
**Instructor key:** Neighbour `sat-5g-b` has no signed evidence; `/handover/request` with caller-supplied neighbour ID returns `accepted` and session log shows the session continues under `plmn 001-099`. Fix: mutual authentication at handover plus signed neighbour records; fallback is deny handover to unknown neighbours with a coverage-degradation alert.
**Defensive takeaway:** A neighbour list is an allowlist only if entries are verified. Authenticate the peer before handing over a session, monitor handovers to unverified neighbours, and accept that strict verification can cost coverage during outages.

## `ntn-3-2-payload-data-boundary`

**Title:** Payload Data Boundary — Crossing into Housekeeping · **Track/Level:** ntn / 3 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 400 · **Prerequisites:** `ntn-1-1-bus-telemetry-and-commands`
**Flag:** `OCR{payload_customer_id_emitted_in_housekeeping}`
**Scenario:** During a mission review, a customer identifier appears in the telemetry stream that should contain only housekeeping fields. The payload processor and bus share a serialisation helper. Find the leaked record, trace the path, and write a classification decision.
**Objective:** Detect payload data crossing into housekeeping, trace the data boundary failure, and produce a written classification and remediation decision.
**Environment:** `bus:8080` serves `/telemetry` (housekeeping), `/payload/log` (payload metadata), and `/schema/housekeeping`. Synthetic customer ids only (`cust-*`).
**Tasks:**
1. Compare telemetry field names against the housekeeping schema; find undocumented fields.
2. Identify the record containing a payload-scoped identifier and count occurrences.
3. Trace which component emitted it and where validation failed.
4. Write a classification decision: data class, owner, retention, remediation, and residual risk.
**Hints:** (5m) Schema diff before grep; (20m) Field names may be nested under `extra`; (40m) Cross-reference the payload log by timestamp and identifier.
**Test steps:**
- `Housekeeping schema is available` — `curl -fsS http://{target.bus}:8080/schema/housekeeping` → expect `required_fields`.
- `Telemetry contains undocumented field` — Python compares telemetry keys to schema → expect one extra field.
- `Payload identifier appears in telemetry` — Python finds `cust-` outside payload endpoint → expect `payload_id_leak`.
- `Flag endpoint accepts identifier` — post leaked field/identifier → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `classification_decision`, `triage_note`. Report questions: what classification applies, who owns the field, what is the retention risk, and which validation should reject it?
**Alignment:** competencies `NTN-002`, `NTN-005`, `PROF-003`, `PROF-001`; NICE `PD-WRL-001`, `IO-WRL-004`, `DD-WRL-001`; ATT&CK `T1530`, `T1213`, `T1048`; category `space`.
**Workbook / quiz:** chapter "Payload Data Boundary": data-flow diagram; classification labels; 3-question quiz on boundary validation.
**Instructor key:** `extra.payload_customer_ref` appears on 12 telemetry records with value from payload log; added because shared serialiser merged payload metadata. Remediation: schema allowlist at the housekeeping serialiser, separate namespaces, contract test rejecting extra fields, ownership assigned to payload team.
**Defensive takeaway:** Housekeeping and payload are separate data classes with separate owners. Enforce schema allowlists at the boundary, test the contract, and treat leaked payload fields as a privacy/reporting incident, not a cosmetic bug.

## `ntn-4-1-mission-resilience-case`

**Title:** Mission Resilience Case — Fault, Weak Command, Operator Error · **Track/Level:** ntn / 4 · **Difficulty:** advanced · **Minutes:** 120 · **Points:** 600 · **Prerequisites:** `ntn-1-2-housekeeping-integrity`, `ntn-2-1-ttc-replay`, `ntn-2-2-ground-segment-authorisation`, `ntn-3-1-ntn-access-handover`, `ntn-3-2-payload-data-boundary`
**Flag:** `OCR{full_incident_timeline_and_fdir_gap}`
**Scenario:** A full simulated incident: a stuck reaction wheel, an unauthenticated mode change, and an operator's mistaken recovery action occur in one 45-minute window. Reconstruct the timeline, identify where FDIR expectations failed, and write a recovery plan with residual risk.
**Objective:** Reconstruct the incident chain, judge the response against Fault Detection, Isolation and Recovery (FDIR) expectations, and deliver a recovery plan with stated residual risk.
**Environment:** `bus:8080` (`/telemetry`, `/commands/log`), `ground:8080` (`/operator/actions`, `/fd-i/plan`), `ils:8080` (`/incident/feed` synthetic alerts).
**Tasks:**
1. Build a UTC timeline from telemetry, command log, operator actions, and incident feed.
2. Separate technical fault, command flaw, and human error; cite evidence for each.
3. Compare actual response with the FDIR expectations; name one gap and one strength.
4. Write a recovery plan: safe-mode criteria, verification checks, residual risk, and a post-incident control change.
**Hints:** (15m) Sort all four sources into one table before interpreting; (40m) The operator action is a symptom of the missing command record, not the root cause; (80m) FDIR expects detection within one telemetry cycle and isolation without ground intervention where safe.
**Test steps:**
- `All incident feeds are available` — Python fetches telemetry, commands, operator actions, incident feed → expect four sources.
- `Incident timeline covers each phase` — Python checks report contains fault, command, operator, recovery markers → expect `four_phases`.
- `FDIR gap named` — Python validates gap field exists → expect `gap`.
- `Flag endpoint accepts recovery plan digest` — post digest → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `timeline`, `recovery_plan`, `triage_note`, `artifact`; rubric weights timeline 35%, fault/command/human attribution 25%, FDIR judgment 20%, recovery plan 20%. Report questions: what was the earliest detectable signal, what would you automate, and what risk remains after recovery?
**Alignment:** competencies `NTN-001`, `NTN-003`, `NTN-004`, `IR-001`, `IR-006`, `PROF-010`; NICE `PD-WRL-001`, `PD-WRL-003`, `DD-WRL-009`, `IO-WRL-002`; ATT&CK `T0855`, `T0836`, `T1565.001`; category `space`.
**Workbook / quiz:** chapter "Mission Resilience Case": FDIR expectation table; incident timeline template; 5-question capstone concept check.
**Instructor key:** Wheel fault visible in three telemetry fields; unauthenticated `set_mode` accepted; operator issued a duplicate mode command due to stale UI state; FDIR gap: mode change was not cross-checked against command log before alerting. Recovery plan: safe-mode verification by telemetry, command-auth rollout, replay-cache restart check, residual risk = single ground station.
**Defensive takeaway:** Resilience is a system property: telemetry truth, command authentication, and human factors interact. Recover from the fault, but fix the control and detection gaps that let one fault become an incident.

## `ntn-4-2-constellation-and-supply-chain`

**Title:** Constellation and Supply Chain — Ground Software Update Path · **Track/Level:** ntn / 4 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `ntn-3-2-payload-data-boundary`
**Flag:** `OCR{unsigned_ground_update_reaches_constellation}`
**Scenario:** Reading-and-case lab (no live code execution required). Orbital Relay's ground software vendor pushes an update to the constellation. Review the update path, key custody, and approval evidence, then write a supply-chain trust assessment and a safe update policy.
**Objective:** Map the ground software update path and key custody across a simulated constellation, identify the trust failure, and write the control set (signing, pinning, staged rollout, revocation).
**Environment:** `docs` (pack excerpt of synthetic update manifest, signing certificate, approval log, deployment ring) and `console:8080` (`/update/rings`, `/keys`, `/approvals`); synthetic identifiers only.
**Tasks:**
1. Draw the update path: vendor build → signing → ground ingest → constellation ring deployment.
2. Compare key custody records with the stated policy; find the unsigned/self-signed update that reached a ring.
3. Identify which control failed at which boundary (build provenance, signature verification, approval gate).
4. Write a safe-update policy: signing, digest pinning, staged rings, rollback, key rotation, incident notification.
**Hints:** (10m) Start from the approval log timestamp order; (30m) A valid certificate is not the same as a trusted signer — check the key fingerprint against custody records; (55m) The first ring accepted a manifest digest that appears in no signed release record.
**Test steps:**
- `Update records are served` — `curl -fsS http://{target.console}:8080/update/rings` → expect at least three rings.
- `Unsigned update reaches first ring` — Python checks signature chain/release record → expect one unverifiable update.
- `Key custody mismatch exists` — Python compares manifest signer to custody record → expect `mismatch`.
- `Flag endpoint names update id` — post update id and control failure → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `classification_decision`, `artifact`. Report questions: which boundary should reject the update, what does staged rollout limit, and what evidence proves the vendor chain?
**Alignment:** competencies `NTN-005`, `APP-014`, `APP-021`, `APP-022`, `PROF-003`; NICE `DD-WRL-004`, `DD-WRL-005`, `IO-WRL-005`; ATT&CK `T1195.002`, `T1553.002`, `T1543`; category `space`.
**Workbook / quiz:** chapter "Constellation and Supply Chain": update flow diagram; key custody table; 3-question quiz on provenance vs signature validity.
**Instructor key:** Update `upd-2291` signed by an untracked key fingerprint bypassed release approval and landed on ring 1. Control failures: no digest match to signed release record, approval gate scoped by filename, ring 1 had no verification. Policy: verify signature against pinned release key, require digest match to vendor release record, two-person approval, staged rings with rollback.
**Defensive takeaway:** Signatures only matter when the verifier pins the right key and the digest is tied to an approved release. Treat ground software distribution as an untrusted supply chain with staged deployment and a tested rollback.
