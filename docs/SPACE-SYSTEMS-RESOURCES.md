# Space systems resources

Status: **reference register for a proposed aerospace strand.** Nothing here is
vendored, none of it is required by an existing lab, and the licence position is
stated per source below — two of them grant nothing at all.

The platform teaches with deterministic, offline evidence. Space systems are a
real curriculum gap: the catalogue has automotive framing but no ground-segment
or telemetry work. These sources are listed so an instructor can scope that
strand before any lab is written.

## Licence check, 13 December 2026

Checked through the GitHub API (`license` field) per repository. Re-check before
copying anything into the tree; an archived repository can be deleted.

| Source | What it is | Licence (checked) | Handling |
|---|---|---|---|
| [HAS-Qualifier-Challenges](https://github.com/deptofdefense/HAS-Qualifier-Challenges) | DEF CON Hack-A-Sat qualifier challenges: attack and defence against a simulated satellite bus | **MIT** (GitHub-reported), archived | Reference only for now. The one source that could be vendored with its notice; still wants a scoping decision first |
| [hack-a-sat-library](https://github.com/deptofdefense/hack-a-sat-library) | Ground-station and flatsat library from the same programme | **No licence** — grants nothing | Reference only. Do not copy; all rights reserved by default |
| [Open Source Satellite](https://www.opensourcesatellite.org/) | Open-source microsatellite platform: architecture, S-band TT&C, link authentication, FDIR | **No licence statement located** | Reading only. A written permission request is the path, as with the upstream licence question |
| [naruto](https://github.com/deptofdefense/naruto) (archived) | A counter-UAS toolkit that **transmits** WiFi beacon frames to create fake drone targets | **No licence** — grants nothing | **Never executed, never installed.** It is an RF-interference tool, not a lab |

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
