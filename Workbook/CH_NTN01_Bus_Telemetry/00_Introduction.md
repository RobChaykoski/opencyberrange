# NTN01: Spacecraft Telemetry and Ground Command Security

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NTN01` — Spacecraft Telemetry and Ground Command Security
    **Prerequisites:** None
    **Recommended next:** `NTN02` — Housekeeping Integrity
<!-- END GENERATED CHAPTER POSITION -->

**Track:** Non-Terrestrial Systems | **Level:** Introductory/intermediate | **Duration:** 3–4 hours (two exercises plus review)

## Mission briefing
Orbital Relay is a fictional spacecraft and ground-command simulator. You cannot inspect its hardware. You must distinguish a physical or sensor anomaly from a security-control failure using telemetry, command responses and corroborating evidence. No real spacecraft, ground station, radio link or credential is involved.

!!! note "Course code and track slug"
    The course code is **NTS01** (Non-Terrestrial Systems). The platform track
    and lab identifiers use `ntn` (for example
    `ntn-1-1-bus-telemetry-and-commands`). They refer to the same track.

## Prerequisites
- Read JSON and basic HTTP request/response information; use `curl` and Python 3.
- Understand authentication versus authorization and the difference between an observation and an inference.
- Complete the 10-minute warm-up: identify `ts`, `subsystem`, `field`, `value` and `unit` in a sample telemetry row; identify HTTP method, body and response status in a command exchange.

## Learning outcomes
By the end, learners can:
1. Parse, time-order and summarize telemetry by subsystem and measurement.
2. Support an anomaly hypothesis with two independent indicators and discuss alternative explanations.
3. Distinguish command submission, acceptance and observed state transition.
4. Demonstrate a simulated command-policy violation without using external systems.
5. Explain authentication, command authorization, integrity, freshness and anti-replay as distinct properties.
6. Propose and validate a risk-aware remediation, including fail-safe behavior and logging.
7. Produce a concise, timestamped evidence-based triage report.

## Sequence
| Activity | Time | Evidence |
|---|---:|---|
| Orientation and telemetry warm-up | 20 min | Data dictionary and baseline |
| [Exercise 1.1: Telemetry and command triage](01_Bus_Telemetry_and_Commands.md) | 75–90 min | Triage note and command evidence |
| [Exercise 1.2: Command trust and replay](02_Command_Trust_and_Replay.md) | 50–70 min | Control test matrix |
| [Chapter review](03_Chapter_Review.md) | 30–40 min | Incident brief and remediation plan |

Exercise 1.2 is a design review until the simulator extension in
`05_Simulator_Contract_and_Tests.md` passes its acceptance tests.

## Package documents

- [Instructor guide and rubric](04_Instructor_Guide_and_Rubric.md)
- [Simulator contract and acceptance tests](05_Simulator_Contract_and_Tests.md)
- [References and release gates](06_References_and_Release_Gates.md)

## Safety and operational boundaries
- Use only the lab host shown in the RangeBox panel. Do not substitute public IPs, domains or real command systems.
- The simulator may have mutable state. Record baseline first; reset between test cases where supported.
- `set_mode` changes *simulated* state only. Do not infer real spacecraft behavior from the exercise.
- Command replay, signing and policy enforcement in Exercise 1.2 require the simulator features described in the implementation contract; the existing lab may not yet expose them.

## Reference context
CCSDS 355.0-B-2 (Space Data Link Security Protocol) is a relevant space-link security reference, not a claim that this HTTP simulator implements CCSDS. NIST SP 800-82 Rev. 3 provides operational-technology security and safety context. See `06_References_and_Release_Gates.md`.
