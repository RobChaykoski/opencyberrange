# Skill Provenance and Registry Trust (AST02)

**Track:** ai | **Level:** 3 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
Compare a signed and an unsigned skill package in a mock registry. Trace publisher, version, hash, and review record; reject the package that fails the provenance chain and document why.

## Objective
Apply signature, hash, publisher, and review-record checks to a skill package.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /packages` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) List packages and metadata; (2) Verify signatures and digests locally; (3) Trace the review record; (4) Reject the failing package with evidence.

## Hints
- (10m) Compare digest in metadata with computed digest
- (25m) A knowing publisher still requires review
- (45m) A signature on a mutable URL is not enough.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Provenance is a chain: publisher identity, immutable digest, signature, and review record must all verify.

## Concept check
provenance chain diagram; verification checklist; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
