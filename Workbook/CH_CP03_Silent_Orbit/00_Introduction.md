# CP03: Silent Orbit

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `CP03` — Silent Orbit
    **Prerequisites:** `CP02` — Blackout on the Grid
    **Recommended next:** —
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Silent Orbit (satellite telemetry / CCSDS)** (`cyber-physical-3-1-silent-orbit`).

A virtual ground segment has a command composer, telemetry view, and audit log connected to a simulated flight bus over a virtual CCSDS link.

## Chapter outcomes
- Decode CCSDS telemetry/commands, prove replay and unauthenticated command acceptance, then apply and validate signing + allowlist controls.
- Analyse the synthetic evidence for Silent Orbit (satellite telemetry / CCSDS) and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
