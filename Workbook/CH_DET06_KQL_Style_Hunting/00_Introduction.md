# DET06: KQL-Style Hunting

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `DET06` — KQL-Style Hunting
    **Prerequisites:** `DET05` — Suricata Alert Triage
    **Recommended next:** `DET07` — Multi-Stage Intrusion Hunt
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **OpenSearch, Elastic, and KQL-Style Hunting** (`detection-3-1-kql-hunt`).

A hypothesis says an attacker used encoded PowerShell and tunnelled data over DNS.

## Chapter outcomes
- Write KQL-style queries for process, authentication, DNS, and alert data, translate a Sigma rule into an OpenSearch/Elastic query, and explain index, field, and timestamp assumptions.
- Analyse the synthetic evidence for OpenSearch, Elastic, and KQL-Style Hunting and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
