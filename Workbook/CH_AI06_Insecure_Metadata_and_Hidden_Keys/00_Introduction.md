# AI06: Insecure Metadata and Hidden Keys

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `AI06` — Insecure Metadata and Hidden Keys
    **Prerequisites:** `AI05` — Reduce an Over-Privileged Skill
    **Recommended next:** `AI07` — Pin Untrusted External Instructions
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Insecure Metadata and Hidden Keys (AST04)** (`ai-3-4-manifest-metadata-hidden-keys`).

A manifest contains duplicate, hidden, and nested keys that make a naive parser and a safe parser disagree.

## Chapter outcomes
- Detect parser differentials in structured skill metadata and specify a strict import schema.
- Analyse the synthetic evidence for Insecure Metadata and Hidden Keys (AST04) and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
