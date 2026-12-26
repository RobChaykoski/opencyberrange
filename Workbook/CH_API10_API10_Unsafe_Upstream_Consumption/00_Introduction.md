# API10: API10 Unsafe Upstream Consumption

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `API10` — API10 Unsafe Upstream Consumption
    **Prerequisites:** `API09` — API9 API Inventory and Deprecation
    **Recommended next:** —
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **API10 — Unsafe Upstream Consumption** (`web-12-10-unsafe-upstream-consumption`).

A mock service consumes JSON/XML from an upstream partner without size limits, schema validation, or trust checks.

## Chapter outcomes
- Identify unsafe third-party API consumption and harden with schema validation, limits, timeout/circuit breaker, and trust boundaries.
- Analyse the synthetic evidence for API10 and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
