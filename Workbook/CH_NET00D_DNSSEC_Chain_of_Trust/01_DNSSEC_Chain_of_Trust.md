# DNSSEC Chain of Trust

**Track:** network | **Level:** 0 | **Difficulty:** intermediate | **Time:** 45 minutes

## Scenario
Query the signed `range.local` zone with `dig +dnssec`, read `DNSKEY`, `DS`, and `RRSIG`, and validate a signed answer. A second synthetic zone has a broken DS link or expired signature, causing validation failure. Name the broken link and the evidence.

## Objective
Describe the trust chain from root anchor to zone, validate signed answers, and distinguish DNSSEC `SERVFAIL`/`bogus` from unreachable server.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Query DNSKEY/DS/RRSIG for `signed.range.local` and verify chain to trust anchor.
2. Validate an A/TXT answer and record the RRSIG inception/expiration.
3. Query `broken.range.local`; classify result (`SERVFAIL`/`bogus`) versus timeout/no route.
4. Name the broken link (missing/mismatched DS or expired RRSIG) and the record that proves it.

## Hints
- (5m) Start with `dig +dnssec DNSKEY` and `DS`
- (20m) An expired RRSIG is a validation failure even when the answer arrives
- (35m) `SERVFAIL` with RA bit and no answer is different from no response.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, artifact.

Answer these report questions:
- which records form the chain?
- which record failed?
- what is the resolver's correct behavior?
- how would you monitor expiry?

## Defensive takeaway
DNSSEC is a chain: every parent must publish a DS that matches the child's DNSKEY. Monitor signatures for expiry and treat `bogus` as an integrity alarm, not a network outage.

## Concept check
trust-chain diagram; validation states table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
