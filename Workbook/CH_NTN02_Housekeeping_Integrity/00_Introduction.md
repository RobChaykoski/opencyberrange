# NTN02: Housekeeping Integrity

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NTN02` — Housekeeping Integrity
    **Prerequisites:** `NTN01` — Spacecraft Telemetry and Ground Command Security
    **Recommended next:** `NTN03` — TT&C Replay
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Housekeeping Integrity — Telemetry That Lies** (`ntn-1-2-housekeeping-integrity`).

Orbital Relay's ground archive holds yesterday's housekeeping snapshot, but the bus replayed the same window from seed.

## Chapter outcomes
- Compare a signed/streamed bus telemetry copy with the ground archive, detecting and proving a single rewritten field.
- Analyse the synthetic evidence for Housekeeping Integrity and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
