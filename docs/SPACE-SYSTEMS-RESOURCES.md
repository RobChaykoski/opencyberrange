# Space systems resources

Status: **reference register for a proposed aerospace strand.** Nothing here is
vendored, none of it is required by an existing lab, and **no licence has been
verified** — every entry is reference-only until somebody checks it.

The platform teaches with deterministic, offline evidence. Space systems are a
real curriculum gap: the catalogue has automotive framing but no ground-segment
or telemetry work. These sources are listed so an instructor can scope that
strand before any lab is written.

| Source | What it is | Licence | Handling |
|---|---|---|---|
| [HAS-Qualifier-Challenges](https://github.com/deptofdefense/HAS-Qualifier-Challenges) | DEF CON Hack-A-Sat qualifier challenges: attack and defence against a simulated satellite bus | **Unverified** (US Government work; check before any use) | Reference only. Strongest candidate for a hosted lab: software against a simulated bus |
| [hack-a-sat-library](https://github.com/deptofdefense/hack-a-sat-library) | Ground-station and flatsat library from the same programme | **Unverified** | Reference first; design material for a simulator, not a dependency |
| [Open Source Satellite](https://www.opensourcesatellite.org/) | Open-source microsatellite platform: architecture, S-band TT&C, link authentication, FDIR | **Unverified** (design material is published; terms not read) | Curriculum reading. No code to run, no hardware |
| [naruto](https://github.com/deptofdefense/naruto) (archived) | A counter-UAS toolkit that **transmits** WiFi beacon frames to create fake drone targets | **Unverified**, and the fork is an archived copy | **Never executed, never installed.** It is an RF-interference tool, not a lab |

## Why naruto is excluded outright

Naruto broadcasts. Running it interferes with radio spectrum and with any
counter-UAS system in range; a classroom is not an authorised test range, and
"it only emits beacons" does not change the legal position. It is listed so an
instructor who finds it elsewhere knows why the platform does not use it.

## What a space lab could look like

A containerised **satellite bus with a command interface**, modelled on the
qualifier format:

1. **Telemetry inspection.** Read a housekeeping stream; identify the subsystem
   in fault from its own data rather than from a hint.
2. **An unauthenticated command.** Find a command path that accepts a payload
   without authentication or authorisation, and demonstrate the effect.
3. **A written fix.** Propose and justify the control — command authentication,
   replay protection, or a ground-segment authorisation check — and say what it
   does **not** cover.

This shape is deterministic and offline: one container, a socket or HTTP
interface, scripted telemetry, no RF, no hardware, torn down like any other lab.
It also exercises the evidence discipline the platform grades — a claim about a
bus must be supported by the telemetry, not by a guess about it.

## Rules for using these sources

- **Link, do not mirror.** Verify each repository's licence before copying a
  file, a challenge, or a diagram into the tree.
- **No RF, no hardware, no live spacecraft.** Nothing in a lab may transmit, and
  no real ground station is contacted.
- **Synthetic telemetry only.** A lab fixture must be generated for teaching, not
  captured from an operational system.
- **Keep the scope small.** One bus, one fault, one command path; a simulator
  that models a whole mission teaches less than one that models a subsystem
  well.

## Decision on new labs

No lab is added in this change. The strand is proposed, the register records what
exists and what must be checked, and the lab shape above is the first candidate
to scope — after the licences are read and the strand is agreed.
