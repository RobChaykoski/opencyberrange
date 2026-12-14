# Release 5.65.56 deliverables

Date: 14 December 2026

The first lab of the non-terrestrial strand, and the category that makes it
findable.

## The lab

`ntn-1-1-bus-telemetry-and-commands` — category **space**, track Space.

- **Fixture** (`containers/bus/bus_server.py`): a seeded satellite bus serving
  1,800 s of housekeeping telemetry and three endpoints — `/telemetry`,
  `/ground/notes`, `/command`.
- **Fault:** a stuck reaction wheel. Three fields corroborate it — speed
  standard deviation collapses (17.97 → 0.23 rpm), attitude error grows
  (0.02° → 0.47°), heater duty starts cycling (σ 0.65 → 4.19). Nothing is
  labelled a fault.
- **Flaw:** `set_mode` is accepted with no credential and no replay guard; the
  ground notes state the policy it violates.
- **Assessment:** the triage note, the captured command demonstration, and the
  rationale. The contract carries **no flag weight**; the flag exists for
  catalogue parity.

## The category

`space` is now a first-class category: schema, `validate-lab.py`, an
`enrich_lab_metadata` profile (telemetry, command authentication, replay, data
boundary), a NICE mapping beside `network-analysis` plus IO-WRL-002, and
**Skill DNA → defender**. The catalogue filter is data-driven, so the category
appears when discovery registers the lab.

## Content

`Workbook/CH_NTN01_Bus_Telemetry/` — a chapter introduction and the exercise,
with before-you-begin, scenario, background, four tasks, five analysis
questions, and reporting. Wording is due a Copilot pass.

## Verification

- `validate_lab_metadata.py`: 224 labs OK, including `ntn-1-1`.
- `lint_labs.py --check`: 0 errors, 0 warnings.
- `check-lab-topology.py --check`: OK across 16 labs with edges.
- Fixture verified locally: the plateau, the attitude growth, and the heater
  cycling all reproduce from the seed; the unauthenticated mode change returns
  `accepted: true`.
- **Not verified locally:** the skill-DNA branch mapping (its tests are
  DB-backed and skip without `TEST_DATABASE_URL`), and no live harness run.
- **Not verified at all yet:** a learner walkthrough — the workbook is new.

## Deployment

No migration. Discovery must run on each host for the lab to enter the catalogue.
