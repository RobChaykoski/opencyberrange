# Track: Non-Terrestrial Systems Security

Status: **integrated track, published December 2026.** The eight labs from
`ntn-1-1-bus-telemetry-and-commands` through `ntn-4-2-constellation-and-supply-chain`
now ship as deterministic simulators and workbook chapters. The track owns the
space, air, and non-terrestrial network (NTN) attack surface — bus, ground
segment, TT&C, and satellite access — rather than vehicle systems.

Track slug: `ntn`. Learner-facing title: **Non-Terrestrial Systems Security**.

Lab slugs follow the **catalogue convention** — `{track}-{level}-{n}-{name}`, as
`osint-1-1-public-footprint` and `linux-2-1` do — so this track uses
`ntn-1-1-bus-telemetry-and-commands` through `ntn-4-2-…`. The `AUTO-01` style in
the automotive pathway table is a planning label, not a catalogue slug; automotive
slugs are assigned at build time like every other lab. Decided 13 December 2026.

## Scope

| In scope | Out of scope |
|---|---|
| Satellite bus and payload command paths (simulated) | Live spacecraft, real ground stations |
| Ground-segment authentication and authorisation | RF transmission of any kind |
| Telemetry and housekeeping as evidence | Orbit mechanics beyond a plotted ground track |
| TT&C replay, spoofing and command injection (against a simulator) | Jamming, or anything that emits |
| NTN access security: satellite 5G, HAPS, UAV links (modelled) | Flight hardware, SDR work, benchtop RF |

The boundary is the same one the platform already holds for OT and automotive:
the learner reasons about the system from its data, and nothing in a lab
transmits or touches a real device.

## Ladder

Four levels, two labs each. `buildable` means the fixture is a container plus
scripted data; `reading` means the topic is taught through a case and a reading
list because it needs hardware.

| Level | Lab | Shape | State |
|---|---|---|---|
| 1 | `ntn-1-1-bus-telemetry-and-commands` | Stuck reaction wheel plus an unauthenticated `set_mode`; triage from telemetry, then a fix with its limits | Scoped — see [`LAB-SCOPE-SATELLITE-BUS.md`](LAB-SCOPE-SATELLITE-BUS.md) |
| 1 | `ntn-1-2-housekeeping-integrity` | Telemetry that lies: a field rewritten between the bus and the ground archive; find the discontinuity and prove which copy is authentic | Buildable |
| 2 | `ntn-2-1-ttc-replay` | A command accepted twice; a nonce and a window are the control, and both have failure modes to state | Buildable |
| 2 | `ntn-2-2-ground-segment-authorisation` | One operator account can reach a command another role should not; policy vs behaviour, proven from the ground log | Buildable |
| 3 | `ntn-3-1-ntn-access-handover` | A satellite-5G handover that trusts an unverified neighbour; model the trust decision and its cost | Buildable |
| 3 | `ntn-3-2-payload-data-boundary` | Payload telemetry crossing into housekeeping; a data-boundary case with a written classification decision | Buildable |
| 4 | `ntn-4-1-mission-resilience-case` | A full incident: fault, weak command, operator error, and a recovery plan judged against FDIR expectations | Buildable (capstone) |
| 4 | `ntn-4-2-constellation-and-supply-chain` | Ground software update path and key custody across a constellation; reading and case, no code | Reading |

## Competency and evidence

- **Primary:** systems security — reasoning about a machine from its telemetry,
  and stating a control with what it does not cover.
- **Secondary:** network defence — access control at the ground segment, replay
  and authentication at the link.
- Evidence is the analyst note plus the captured demonstration, submitted through
  `lab_submissions`; the capstone adds a recovery plan with a stated residual
  risk.
- The NTN labs are now built and carry baseline-derived contracts pending SME
  attestation, in the same batch style as the original 223; the catalogue now
  has 312 contracts.

## Why a separate track

Automotive is about a vehicle on the ground with a CAN bus and a diagnostic
port. This is about a system you cannot touch, whose only observable is a
telemetry stream and whose control plane is a link. The evidence discipline is
the same; the mental model, the failure modes, the controls, and even the
tooling are not.

| | Automotive (`auto`) | Non-terrestrial (`ntn`) |
|---|---|---|
| Physical access | CAN bus, OBD-II, adapters | None; telemetry and a link |
| Core artifact | Frame traces, arbitration IDs, UDS | Housekeeping stream, command interface |
| Typical flaw | Weak arbitration/IDS, gateway over-trust | Unauthenticated command, replay, ground-segment authorisation |
| Controls | Segmentation, allowlist IDS, rate limits | Command authentication, nonce windows, role checks, FDIR |
| Hosted shape | `vcan` plus `can-utils` | A simulated bus, no RF |
| Sharing | **None.** Separate slugs, labs, and contracts | |

Folding NTN into the automotive pathway would let one track carry two unrelated
threat models, and the automotive benchtop guidance has no meaning for a
spacecraft. The two tracks may share the *grading* discipline — evidence, method,
a control stated with its limits — but not content.

## Uniqueness and the expected NICE overlap

The tracks are **unique in content, not in workforce mapping**. A learner who
takes both should never do the same exercise twice; but both will legitimately
attest some of the same NICE work roles, and that is not a defect.

- **Unique means:** distinct slugs, distinct labs, distinct fixtures, and a
  competency contract per lab. No lab is shared, cross-listed, or counted toward
  both tracks.
- **Overlap is expected:** roles such as Systems Security Analysis, Cyber Defense
  Analysis, and Vulnerability Assessment are broad enough to be attested from a
  CAN frame trace or from a telemetry stream. The role is the same; the evidence
  is not.
- **What distinguishes them** is the artifact a learner produces and the control
  they defend — segmentation and IDS for a vehicle, command authentication and
  ground-segment authorisation for a spacecraft.
- **Guardrail:** each contract names one primary domain, and the NICE mapping is
  derived per lab by the existing generator. If two labs attest the same role,
  their evidence requirement must still differ; a reviewer who cannot tell the
  two artifacts apart has found a content problem, not a mapping problem.

## Constraints

- **Simulation only.** Bus, ground segment, and NTN access are modelled; no RF,
  no flight hardware, no live service.
- **Deterministic.** A seed reproduces the telemetry and the fault.
- **Nothing copied.** The MIT Hack-A-Sat material may inform structure; its text,
  assets, and flags do not enter the tree. The ground library grants nothing.
- **No learner data in exports.** Unchanged from the platform rule.

## Decisions

Settled 13 December 2026, to unblock the build:

1. **Level names:** Foundations / Practitioner / Analyst / Lead. Age-neutral, and
   consistent with the Beginning Cybersecurity rename that removed school and
   grade framing.
2. **`ntn-3-1` models the trust decision, not the 5G stack.** A simplified
   neighbour list with a handover policy teaches the control — who is trusted,
   on what evidence, at what cost — in a fixture that stays small and
   deterministic. Protocol-level satellite-5G modelling is a later stretch, and
   would need its own scoping note.
3. **The capstone carries evidence, not a certificate.** Certificates imply an
   institutional issuer, wording, and a verification surface; those sit with the
   open legal-readiness work (entity, certificate wording, minors) and should not
   be invented by a lab.

## Sources

[`SPACE-SYSTEMS-RESOURCES.md`](SPACE-SYSTEMS-RESOURCES.md) — reference-only, with
the licence position of each.
