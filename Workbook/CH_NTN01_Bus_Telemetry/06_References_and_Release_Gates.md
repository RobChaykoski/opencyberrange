# References, Roadmap and Release Decision

## Authoritative references
- CCSDS, **Space Data Link Security Protocol**, CCSDS 355.0-B-2 (July 2022): https://ccsds.org/Pubs/355x0b2.pdf
- NIST, **SP 800-82 Rev. 3: Guide to Operational Technology (OT) Security** (2023): https://csrc.nist.gov/pubs/sp/800/82/r3/final
- Aerospace Corporation, **SPARTA CM0033 Replay Protection**: https://sparta.aerospace.org/countermeasures/CM0033

These are conceptual references for security engineering; the Orbital Relay simulator is not claimed to implement the standards.

## Maturation roadmap
| Stage | Scope | Done when |
|---|---|---|
| 1. Repair (1–2 days) | Normalize host instructions; baseline/state verification; timestamp ordering; report template | Exercise 1.1 reproducible from clean lab |
| 2. Instrument (2–4 days) | State endpoint, deterministic reset, audit correlation, seed/fixture manifest | T01–T03, T11, T13–T14 pass |
| 3. Hardened mode (4–7 days) | Training fixtures, signing, authorization, anti-replay, safety interlocks | T04–T12 pass |
| 4. Pilot (2–3 sessions) | Beginner usability, rubric calibration, accessibility, defect triage | 80% of pilot learners complete baseline and submit usable evidence; no critical blockers |

Time ranges are planning estimates, not measurements of the existing codebase.

## Pilot feedback measures
- Time to first successful telemetry fetch (target <= 10 minutes).
- Proportion correctly distinguishing command acceptance from execution (target >= 80%).
- Proportion identifying two independent anomaly indicators (target >= 75%).
- Percentage of assessments containing explicit uncertainty (target >= 80%).
- Critical instruction defects (target zero); accessibility blockers (target zero).

## Future modules, only after quality gates
1. Telemetry integrity and spoofed sensor data (compare independent observables).
2. Delayed or intermittent links, time synchronization and replay-window design.
3. Ground-station key rotation, incident response and command auditability.
4. Mission operations tabletop: competing safety, availability and security priorities.

## Versioning
Mark this package **curriculum draft v0.2**. The two original source files were reviewed, but no running simulator or learner pilot was available to validate their behavior. Instructor guide and simulator contract identify proposed behavior separately from documented endpoints.
