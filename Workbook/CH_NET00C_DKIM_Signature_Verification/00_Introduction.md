# NET00C: DKIM Signature Verification

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NET00C` — DKIM Signature Verification
    **Prerequisites:** `NET00B` — DMARC and Alignment
    **Recommended next:** `NET00D` — DNSSEC Chain of Trust
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **DKIM Signature Verification** (`network-0-5-dkim-signature-verification`).

Retrieve the selector public key from DNS, verify a valid DKIM-signed message, then verify a second message whose body was changed after signing.

## Chapter outcomes
- Explain what DKIM signs and does not sign, verify signatures with a local tool, and explain why a valid DKIM signature is not proof of sender trustworthiness.
- Analyse the synthetic evidence for DKIM Signature Verification and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
