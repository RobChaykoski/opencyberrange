# DKIM Signature Verification

**Track:** network | **Level:** 0 | **Difficulty:** beginner | **Time:** 40 minutes

## Scenario
Retrieve the selector public key from DNS, verify a valid DKIM-signed message, then verify a second message whose body was changed after signing. Inspect `DKIM-Signature`, `b=`, `bh=`, canonicalization, and selector.

## Objective
Explain what DKIM signs and does not sign, verify signatures with a local tool, and explain why a valid DKIM signature is not proof of sender trustworthiness.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /messages/valid.eml` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Retrieve selector key TXT and record selector/algorithm.
2. Verify `valid.eml` and record `pass`.
3. Verify `tampered.eml`, compare `bh=` with body hash, and identify changed line/body region.
4. Explain what DKIM does not cover (From display name, header From, replay/forwarding, sender intention).

## Hints
- (5m) Read the DKIM-Signature tags before verifying
- (15m) The selector in `s=` maps to DNS name
- (30m) A matching `b=` signature over a body whose hash differs from `bh=` fails verification.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, artifact.

Answer these report questions:
- which canonicalization applies?
- which header/body changed?
- what DKIM does not prove?

## Defensive takeaway
DKIM protects signed content in transit, not sender honesty; pair it with DMARC alignment, transport security, and user education.

## Concept check
signing/verification flow; canonicalization table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
