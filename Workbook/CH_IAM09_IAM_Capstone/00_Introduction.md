# IAM09: IAM Capstone

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `IAM09` — IAM Capstone
    **Prerequisites:** `IAM03` — Entra ID and Hybrid Identity, `IAM06` — Federation: SAML and OIDC, `IAM08` — OpenIAM Identity Governance
    **Recommended next:** `FOR01` — Memory Forensics
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **IAM Capstone — Federated Access Incident** (`identity-7-1-iam-capstone`).

A synthetic federated identity incident spans directory, IdP, SaaS application, and access review: a service account is compromised, a token is replayed through a wildcard redirect, and a stale entitlement enables data access.

## Chapter outcomes
- Correlate identity telemetry across the IAM stack, contain an active identity incident, and design governance remediation.
- Analyse the synthetic evidence for IAM Capstone and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
