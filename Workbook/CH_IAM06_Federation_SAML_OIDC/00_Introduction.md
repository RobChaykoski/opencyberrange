# IAM06: Federation: SAML and OIDC

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `IAM06` — Federation: SAML and OIDC
    **Prerequisites:** `IAM04` — Keycloak and OIDC, `IAM05` — Authentik and MFA
    **Recommended next:** `IAM07` — Access Review and Joiner/Mover/Leaver
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Federation — SAML and OIDC Trust Boundaries** (`identity-5-1-saml-oidc-federation`).

A federated mock service trusts a SAML IdP; the SP accepts an unsigned assertion and matches the wrong NameID attribute.

## Chapter outcomes
- Validate SAML signature and attribute mapping, compare OIDC validation, and apply least-privilege federation.
- Analyse the synthetic evidence for Federation and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
