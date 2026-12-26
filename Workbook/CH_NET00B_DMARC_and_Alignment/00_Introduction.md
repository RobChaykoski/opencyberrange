# NET00B: DMARC and Alignment

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NET00B` — DMARC and Alignment
    **Prerequisites:** `NET04` — Device Topology and Routed Paths
    **Recommended next:** `NET00C` — DKIM Signature Verification
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **DMARC Policy and Alignment** (`network-0-4-dmarc-policy-alignment`).

A synthetic message from `alerts@mail.range.local` claims to come from `range.local`.

## Chapter outcomes
- Explain DMARC policy (`p=`, `sp=`, `rua=`, `adkim`/`aspf`), distinguish authentication from alignment, and state a receiver decision with evidence.
- Analyse the synthetic evidence for DMARC Policy and Alignment and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
