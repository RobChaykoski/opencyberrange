# DET04: Zeek Network Evidence

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `DET04` — Zeek Network Evidence
    **Prerequisites:** `DET03` — Sigma Rule Authoring and Review
    **Recommended next:** `DET05` — Suricata Alert Triage
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Zeek Network Evidence** (`detection-2-2-zeek-dns-tunnel`).

A workstation is beaconing to a domain that resolves normally for everyone else, but one label is unusually long and repeated.

## Chapter outcomes
- Build a baseline from Zeek conn and DNS logs, identify a long-label TXT query consistent with DNS tunnelling, and correlate the DNS answer, HTTP POST, and host process evidence.
- Analyse the synthetic evidence for Zeek Network Evidence and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
