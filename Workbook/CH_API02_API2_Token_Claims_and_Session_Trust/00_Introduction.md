# API02: API2 Token Claims and Session Trust

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `API02` — API2 Token Claims and Session Trust
    **Prerequisites:** `API01` — API1 Basket Object Authorization
    **Recommended next:** `API03` — API3 Mass Assignment
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **API2 — Token Claims and Session Trust** (`web-12-2-token-claims-session-trust`).

A mock API accepts JWTs; one route trusts a role claim from the token without verifying signature algorithm and another never checks `exp`.

## Chapter outcomes
- Identify broken authentication and token validation flaws and specify strict JWT validation.
- Analyse the synthetic evidence for API2 and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
