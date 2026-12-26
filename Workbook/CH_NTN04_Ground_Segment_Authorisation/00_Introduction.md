# NTN04: Ground-Segment Authorisation

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NTN04` — Ground-Segment Authorisation
    **Prerequisites:** `NTN03` — TT&C Replay
    **Recommended next:** `NTN05` — NTN Access Handover
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Ground-Segment Authorisation — Policy vs Behaviour** (`ntn-2-2-ground-segment-authorisation`).

Orbital Relay's ground policy says only the engineering role may issue `set_mode`, and only the flight director may issue `safe_mode`.

## Chapter outcomes
- Compare stated role policy with actual command authorisation, identify the missing check, and propose enforcement with audit evidence.
- Analyse the synthetic evidence for Ground-Segment Authorisation and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
