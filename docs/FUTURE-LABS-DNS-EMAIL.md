# Future labs: DMARC, DKIM, and DNSSEC

Status: **integrated into the Network Security catalogue.** The three
`network-0-4` to `network-0-6` labs ship as deterministic simulator labs with
workbook pages. The shared design notes below remain the authoring contract.

These three labs extend the Network Security track after
`network-0-2-dns-basics` and `network-0-3-name-or-network`. They teach the
records and signatures that make email and DNS trustworthy, using an offline
synthetic zone and synthetic mail. No real domain, mailbox, or public resolver
is required.

## Shared design

- **Zone:** a local authoritative zone `range.local`, signed for DNSSEC, with
  `mail.range.local` and a synthetic sender domain.
- **Mail:** headers and message bodies are files or a local SMTP sink. The lab
  never sends mail to a real address.
- **Evidence:** DNS query output, message headers, signature-validation output,
  and a short finding. Each lab uses the existing evidence notebook and
  instructor rubric.
- **Determinism:** fixtures are versioned; a broken signature or expired RRSIG
  is produced deliberately, not by clock drift.
- **Safety:** no public DNS dependency, no real credentials, no real personal
  data, no live email delivery.

## Lab 1 — DMARC policy and alignment

**Slug:** `network-0-4-dmarc-policy-alignment`
**Prerequisites:** `network-0-2-dns-basics`, `network-0-3-name-or-network`
**Time:** 35 minutes

Learners retrieve `_dmarc.range.local` TXT, read `p=`, `sp=`, `rua=`, and
`adkim`/`aspf`, then compare the visible From domain with the authenticated
SPF/DKIM domain. A synthetic message passes SPF but fails DMARC alignment; a
second message is aligned.

**Objectives**

- Explain DMARC policy (`none`, `quarantine`, `reject`) and alignment.
- Distinguish authentication from alignment.
- Decide what a receiver should do with each message and state the evidence.

**Evidence:** the TXT record, the two message headers, and a one-paragraph
receiver decision.

## Lab 2 — DKIM signature verification

**Slug:** `network-0-5-dkim-signature-verification`
**Prerequisites:** `network-0-4-dmarc-policy-alignment`
**Time:** 40 minutes

Learners retrieve the selector key from DNS, verify a valid signature, then
verify a message whose body was changed after signing. They inspect
`DKIM-Signature`, `b=`, `bh=`, canonicalization, and the selector.

**Objectives**

- Explain what DKIM signs and what it does not sign.
- Verify a signature with a local verifier.
- Explain why a valid DKIM signature is not proof that the sender is trustworthy.

**Evidence:** the DNS key record, the verifier output for both messages, and a
short explanation of the tampered body.

## Lab 3 — DNSSEC chain of trust

**Slug:** `network-0-6-dnssec-chain-of-trust`
**Prerequisites:** `network-0-5-dkim-signature-verification`
**Time:** 45 minutes

Learners query with `dig +dnssec`, read `DNSKEY`, `DS`, and `RRSIG`, and validate
a signed answer. A second zone has a broken DS link or an expired signature; the
resolver returns `SERVFAIL` or `bogus`.

**Objectives**

- Describe the chain from the trust anchor to the zone.
- Validate a signed answer and identify the records that prove it.
- Distinguish `SERVFAIL` caused by DNSSEC from an unreachable server.

**Evidence:** the query output, the validation result, and a finding that names
the broken link.

## Assessment and progression

Each lab builds on the previous one:

```text
DNS basics -> name resolution -> DMARC -> DKIM -> DNSSEC
```

The automated tests prove the sample is solvable. The instructor rubric grades
the finding: observation, interpretation, confidence, and the recommended
receiver or resolver action.

## Why these labs

- They are ordinary defensive skills, not exotic topics.
- They fit the existing Network Security track and the local DNS infrastructure.
- They add email and DNS integrity without any public target or real mail.
- They give the SOC and DFIR pathways a natural bridge into mail authentication.
