# DMARC Policy and Alignment

**Track:** network | **Level:** 0 | **Difficulty:** beginner | **Time:** 35 minutes

## Scenario
A synthetic message from `alerts@mail.range.local` claims to come from `range.local`. Retrieve `_dmarc.range.local` TXT, compare the visible From domain with authenticated SPF/DKIM domains, and decide which message fails alignment even though SPF passes.

## Objective
Explain DMARC policy (`p=`, `sp=`, `rua=`, `adkim`/`aspf`), distinguish authentication from alignment, and state a receiver decision with evidence.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /messages/m1.eml` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Query `_dmarc.range.local` TXT and `mail.range.local` SPF TXT; record policy and alignment modes.
2. Read both synthetic message headers; extract `Authentication-Results` (SPF pass/fail, DKIM domain, From domain).
3. Decide receiver action for each message using policy (`quarantine`/`reject`) and alignment.
4. Write a one-paragraph receiver decision and one control that would tighten the gap.

## Hints
- (5m) Query the TXT records first
- (15m) SPF checks envelope sender, DMARC checks alignment with header From
- (25m) A passing SPF for a different domain is not alignment.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, artifact.

Answer these report questions:
- what passes?
- what fails?
- what should the receiver do?
- which policy change would reduce the weakness?

## Defensive takeaway
Authentication alone is not enough; DMARC requires alignment with the visible From domain. Publish a strict policy after monitoring and enforce DKIM at the sending boundary.

## Concept check
SPF vs DKIM vs DMARC table; alignment exercise; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
