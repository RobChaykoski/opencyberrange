# PLAT08: Istio Service Mesh

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `PLAT08` — Istio Service Mesh
    **Prerequisites:** `PLAT02` — Kubernetes Fundamentals and Hardening
    **Recommended next:** `PLAT09` — Platform Engineering Capstone
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Istio Service Mesh — mTLS, Authorization, and Traffic Shift** (`platform-8-1-istio-service-mesh`).

A mock Istio mesh runs in permissive mTLS mode and a workload trusts the `x-user` header from any caller.

## Chapter outcomes
- Apply mesh identity, mTLS strictness, and authorization policy; explain what the mesh does not cover.
- Analyse the synthetic evidence for Istio Service Mesh and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
