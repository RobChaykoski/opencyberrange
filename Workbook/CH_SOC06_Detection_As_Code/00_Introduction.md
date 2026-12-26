# SOC06: Detection as Code

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `SOC06` — Detection as Code
    **Prerequisites:** `SOC02` — Network Detection with Suricata, `SOC04` — Endpoint and Vulnerability Detection with Wazuh
    **Recommended next:** `SOC07` — Host Defense with Fail2Ban
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Detection as Code** (`soc-6-1-detection-as-code`).

A local CI fixture validates Sigma rules and deploys them to a mock SIEM only when the pull request passes tests and review.

## Chapter outcomes
- Treat detections as reviewed code: test positive/negative cases, require review, and deploy only passing rules.
- Analyse the synthetic evidence for Detection as Code and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
