# DET02: Sysmon Process and Network Telemetry

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `DET02` — Sysmon Process and Network Telemetry
    **Prerequisites:** `DET01` — Windows Event Log Triage
    **Recommended next:** `DET03` — Sigma Rule Authoring and Review
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Sysmon Process and Network Telemetry** (`detection-1-2-sysmon-process-tree`).

An analyst suspects a malicious document opened on `fin-laptop07.lab.example`.

## Chapter outcomes
- Reconstruct an Office-to-PowerShell process tree from Sysmon Event ID 1, correlate Event ID 3 with DNS/TLS flow names, and identify Event ID 10 LSASS access.
- Analyse the synthetic evidence for Sysmon Process and Network Telemetry and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
