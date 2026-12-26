# CP01: Ghost Horizon

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `CP01` — Ghost Horizon
    **Prerequisites:** None
    **Recommended next:** `CP02` — Blackout on the Grid
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Ghost Horizon (GNSS spoofing)** (`cyber-physical-1-1-ghost-horizon`).

A simulated UAV accepts signed commands on its command link but also accepts unsolicited `GPS_INPUT`/`HIL_GPS` telemetry messages.

## Chapter outcomes
- Identify the GNSS input trust boundary, inject a plausible position ramp, observe geofence/failsafe transition, and read the `STATUSTEXT` diagnostic.
- Analyse the synthetic evidence for Ghost Horizon (GNSS spoofing) and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
