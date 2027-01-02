# WAF01: WAF1 BunkerWeb Edge Baseline and Log Triage

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `WAF01` — WAF1 BunkerWeb Edge Baseline and Log Triage
    **Prerequisites:** `WEB11` — Modern Application Security
    **Recommended next:** `WAF02` — WAF2 BunkerWeb CRS Tuning and Exceptions
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **BunkerWeb Edge: Baseline and Log Triage** (`web-13-1-bunkerweb-edge-baseline-tuning`).

A training range is evaluating a BunkerWeb edge in front of its learning platform. The edge runs with platform-compatible settings and a detect-only ModSecurity baseline, and the learner reads the baseline and synthetic CRS transactions before recommending enforcement.

## Chapter outcomes
- Read BunkerWeb edge settings for reverse proxy, WebSocket, upload, and method compatibility.
- Interpret ModSecurity CRS transaction records in detect-only mode.
- Distinguish a legitimate lab answer from a scanner or attack probe.
- Write a baseline note that recommends detect mode before enforcement.

## Safety and scope
All data, hostnames, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service. See [`docs/BUNKERWEB-WAF.md`](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/BUNKERWEB-WAF.md) for the optional platform edge runbook.
