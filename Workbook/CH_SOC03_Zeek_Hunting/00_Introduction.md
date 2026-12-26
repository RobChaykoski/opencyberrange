# SOC03: Network Metadata and Hunting with Zeek

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `SOC03` — Network Metadata and Hunting with Zeek
    **Prerequisites:** `SOC02` — Network Detection with Suricata
    **Recommended next:** `SOC04` — Endpoint and Vulnerability Detection with Wazuh
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Network Metadata and Hunting with Zeek** (`soc-3-1-network-metadata-zeek`).

Using Zeek conn/DNS/HTTP logs, find the DNS tunnel, join it to the HTTP session by IP and timing, and name the host that originated it..

## Chapter outcomes
- Hunt through metadata, build a session chain, and document evidence with Zeek UIDs.
- Analyse the synthetic evidence for Network Metadata and Hunting with Zeek and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
