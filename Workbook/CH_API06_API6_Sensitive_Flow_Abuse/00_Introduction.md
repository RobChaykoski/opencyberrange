# API06: API6 Sensitive Flow Abuse

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `API06` — API6 Sensitive Flow Abuse
    **Prerequisites:** `API05` — API5 Function-Level Authorization
    **Recommended next:** `API07` — API7 SSRF
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **API6 — Sensitive Flow Abuse Review** (`web-12-6-sensitive-flow-abuse-review`).

A mock password-reset flow accepts unlimited attempts and does not bind the reset token to the requester.

## Chapter outcomes
- Review business flows for abuse and add throttling, binding, and audit signals.
- Analyse the synthetic evidence for API6 and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
