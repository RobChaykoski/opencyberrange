# Network Security — DNS and email integrity labs — CTF-format content

Source: `docs/FUTURE-LABS-DNS-EMAIL.md`. These extend the Network Security track
after `network-0-2-dns-basics` and `network-0-3-name-or-network`. Shared design:
local authoritative zone `range.local` signed for DNSSEC, synthetic mail
headers and message bodies, a local SMTP sink, and fixtures that produce broken
signatures deliberately rather than by clock drift. No public DNS dependency,
real domain, mailbox, or credential.

## `network-0-4-dmarc-policy-alignment`

**Title:** DMARC Policy and Alignment · **Track/Level:** network / 0 · **Difficulty:** beginner · **Minutes:** 35 · **Points:** 200 · **Prerequisites:** `network-0-2-dns-basics`, `network-0-3-name-or-network`
**Flag:** `OCR{spf_pass_but_dmarc_alignment_fails}`
**Scenario:** A synthetic message from `alerts@mail.range.local` claims to come from `range.local`. Retrieve `_dmarc.range.local` TXT, compare the visible From domain with authenticated SPF/DKIM domains, and decide which message fails alignment even though SPF passes.
**Objective:** Explain DMARC policy (`p=`, `sp=`, `rua=`, `adkim`/`aspf`), distinguish authentication from alignment, and state a receiver decision with evidence.
**Environment:** `dns-sim:5380` authoritative DNS for `range.local` (queries via `dig @dns-sim -p 5380`), `mail-sim:8080` (`/messages/m1.eml`, `/messages/m2.eml`), local tooling `dig`, `python3`.
**Tasks:**
1. Query `_dmarc.range.local` TXT and `mail.range.local` SPF TXT; record policy and alignment modes.
2. Read both synthetic message headers; extract `Authentication-Results` (SPF pass/fail, DKIM domain, From domain).
3. Decide receiver action for each message using policy (`quarantine`/`reject`) and alignment.
4. Write a one-paragraph receiver decision and one control that would tighten the gap.
**Hints:** (5m) Query the TXT records first; (15m) SPF checks envelope sender, DMARC checks alignment with header From; (25m) A passing SPF for a different domain is not alignment.
**Test steps:**
- `DMARC record is served` — `dig +short TXT _dmarc.range.local @127.0.0.1 -p 5380` via lab helper → expect `v=DMARC1` and `p=quarantine`.
- `SPF record is served` — `dig +short TXT mail.range.local` → expect `v=spf1` allowing the synthetic sender range.
- `Unaligned message identified` — Python compares From domain and SPF domain for both messages → expect `m1_unaligned`.
- `Flag endpoint accepts decision` — POST `{message_id, action}` → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `artifact`. Report questions: what passes, what fails, what should the receiver do, and which policy change would reduce the weakness?
**Alignment:** competencies `NET-021`, `NET-024`, `NET-035`, `PROF-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `PD-WRL-004`; ATT&CK `T1566`, `T1657`, `T1071.004`; category `network`.
**Workbook / quiz:** chapter "DMARC and Alignment": SPF vs DKIM vs DMARC table; alignment exercise; 3-question quiz.
**Instructor key:** `m1` has SPF pass for `bounce.other.range.local` but From `range.local`, so DMARC fails alignment under `aspf=r`; `m2` has aligned SPF/DKIM and passes. Receiver action for `m1`: quarantine per policy; tighten by enforcing DKIM signing and rejecting unaligned senders.
**Defensive takeaway:** Authentication alone is not enough; DMARC requires alignment with the visible From domain. Publish a strict policy after monitoring and enforce DKIM at the sending boundary.

## `network-0-5-dkim-signature-verification`

**Title:** DKIM Signature Verification · **Track/Level:** network / 0 · **Difficulty:** beginner · **Minutes:** 40 · **Points:** 250 · **Prerequisites:** `network-0-4-dmarc-policy-alignment`
**Flag:** `OCR{body_modified_after_dkim_signing}` 
**Scenario:** Retrieve the selector public key from DNS, verify a valid DKIM-signed message, then verify a second message whose body was changed after signing. Inspect `DKIM-Signature`, `b=`, `bh=`, canonicalization, and selector.
**Objective:** Explain what DKIM signs and does not sign, verify signatures with a local tool, and explain why a valid DKIM signature is not proof of sender trustworthiness.
**Environment:** `dns-sim:5380` serves `selector1._domainkey.mail.range.local` TXT; `mail-sim:8080` (`/messages/valid.eml`, `/messages/tampered.eml`); `python3` with `dkimpy` or lab verifier endpoint `/verify/dkim`.
**Tasks:**
1. Retrieve selector key TXT and record selector/algorithm.
2. Verify `valid.eml` and record `pass`.
3. Verify `tampered.eml`, compare `bh=` with body hash, and identify changed line/body region.
4. Explain what DKIM does not cover (From display name, header From, replay/forwarding, sender intention).
**Hints:** (5m) Read the DKIM-Signature tags before verifying; (15m) The selector in `s=` maps to DNS name; (30m) A matching `b=` signature over a body whose hash differs from `bh=` fails verification.
**Test steps:**
- `DKIM key is served` — query `selector1._domainkey.mail.range.local` TXT → expect `v=DKIM1` and `p=`.
- `Valid message verifies` — local verifier on `/messages/valid.eml` → expect `pass`.
- `Tampered message fails` — local verifier on `/messages/tampered.eml` → expect `body_hash_mismatch`.
- `Flag endpoint accepts verifier evidence` — POST selector/result → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `artifact`. Report questions: which canonicalization applies, which header/body changed, and what DKIM does not prove?
**Alignment:** competencies `NET-021`, `NET-024`, `FOR-006`, `PROF-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `PD-WRL-004`; ATT&CK `T1566`, `T1557`, `T1071.004`; category `network`.
**Workbook / quiz:** chapter "DKIM Signature Verification": signing/verification flow; canonicalization table; 3-question quiz.
**Instructor key:** Key `v=DKIM1; k=rsa; p=...` for selector1; valid message passes relaxed/relaxed; tampered message body line changed, `bh` mismatch. DKIM proves integrity of signed content by a domain key, not trustworthy intent.
**Defensive takeaway:** DKIM protects signed content in transit, not sender honesty; pair it with DMARC alignment, transport security, and user education.

## `network-0-6-dnssec-chain-of-trust`

**Title:** DNSSEC Chain of Trust · **Track/Level:** network / 0 · **Difficulty:** intermediate · **Minutes:** 45 · **Points:** 300 · **Prerequisites:** `network-0-5-dkim-signature-verification`
**Flag:** `OCR{broken_ds_link_causes_bogus_answer}` 
**Scenario:** Query the signed `range.local` zone with `dig +dnssec`, read `DNSKEY`, `DS`, and `RRSIG`, and validate a signed answer. A second synthetic zone has a broken DS link or expired signature, causing validation failure. Name the broken link and the evidence.
**Objective:** Describe the trust chain from root anchor to zone, validate signed answers, and distinguish DNSSEC `SERVFAIL`/`bogus` from unreachable server.
**Environment:** `dns-sim:5380` hosts `signed.range.local` and `broken.range.local`; local resolver/helper `validate-zone`; synthetic root/DS fixtures.
**Tasks:**
1. Query DNSKEY/DS/RRSIG for `signed.range.local` and verify chain to trust anchor.
2. Validate an A/TXT answer and record the RRSIG inception/expiration.
3. Query `broken.range.local`; classify result (`SERVFAIL`/`bogus`) versus timeout/no route.
4. Name the broken link (missing/mismatched DS or expired RRSIG) and the record that proves it.
**Hints:** (5m) Start with `dig +dnssec DNSKEY` and `DS`; (20m) An expired RRSIG is a validation failure even when the answer arrives; (35m) `SERVFAIL` with RA bit and no answer is different from no response.
**Test steps:**
- `Signed zone chain validates` — helper validates `signed.range.local` → expect `secure`.
- `RRSIG is present` — `dig +dnssec` answer includes `RRSIG` → expect `rrsig`.
- `Broken zone returns bogus/SERVFAIL` — helper validates `broken.range.local` → expect `bogus` or `servfail`.
- `Flag endpoint accepts broken link` — POST `{zone, link}` → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `artifact`. Report questions: which records form the chain, which record failed, what is the resolver's correct behavior, and how would you monitor expiry?
**Alignment:** competencies `NET-021`, `NET-033`, `NET-034`, `PROF-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `PD-WRL-004`; ATT&CK `T1557`, `T1584.002`, `T1071.004`; category `network`.
**Workbook / quiz:** chapter "DNSSEC Chain of Trust": trust-chain diagram; validation states table; 3-question quiz.
**Instructor key:** `broken.range.local` has DS digest mismatch with parent (`DS` publishes digest A, child DNSKEY hashes to B); resolver returns `bogus`/`SERVFAIL`. Monitor RRSIG expiry with automated rollover alerts.
**Defensive takeaway:** DNSSEC is a chain: every parent must publish a DS that matches the child's DNSKEY. Monitor signatures for expiry and treat `bogus` as an integrity alarm, not a network outage.
