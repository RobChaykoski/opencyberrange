# DET05: Suricata Alert Triage

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `DET05` — Suricata Alert Triage
    **Prerequisites:** `DET04` — Zeek Network Evidence
    **Recommended next:** `DET06` — KQL-Style Hunting
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Suricata Alert Triage** (`detection-2-3-suricata-alert-triage`).

The SOC queue has three Suricata alerts for the same window: an HTTP encoded POST, a broad port scan signature, and a policy notice.

## Chapter outcomes
- Separate a true positive from a noisy signature using context, map an alert to its underlying flow and host evidence, and record disposition, severity, and escalation decision.
- Analyse the synthetic evidence for Suricata Alert Triage and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
