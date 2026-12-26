# NET00D: DNSSEC Chain of Trust

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `NET00D` — DNSSEC Chain of Trust
    **Prerequisites:** `NET00C` — DKIM Signature Verification
    **Recommended next:** —
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **DNSSEC Chain of Trust** (`network-0-6-dnssec-chain-of-trust`).

Query the signed `range.local` zone with `dig +dnssec`, read `DNSKEY`, `DS`, and `RRSIG`, and validate a signed answer.

## Chapter outcomes
- Describe the trust chain from root anchor to zone, validate signed answers, and distinguish DNSSEC `SERVFAIL`/`bogus` from unreachable server.
- Analyse the synthetic evidence for DNSSEC Chain of Trust and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
