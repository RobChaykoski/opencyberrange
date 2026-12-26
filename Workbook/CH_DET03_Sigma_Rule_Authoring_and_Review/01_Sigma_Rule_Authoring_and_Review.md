# Sigma Rule Authoring and Review

**Track:** detection | **Level:** 2 | **Difficulty:** intermediate | **Time:** 150 minutes

## Scenario
The detection team needs a maintainable rule for encoded PowerShell launched from Office. Draft a Sigma rule, test it against the synthetic positive event and a benign administrative script, and document false positives.

## Objective
Translate a behaviour into a Sigma logsource, selection, and condition; test positive and benign events; document false positives and a response recommendation.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /sigma/encoded_powershell.yml` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Write a rule with `logsource: category: process_creation, product: windows`, selection on `Image` and `CommandLine|contains: '-enc'`, and `condition: selection`.
2. Run the local rule validator against both datasets; explain why each match is a true or false positive.
3. Add a filter for signed admin scripts only if the benign event proves it; keep the rule reviewable.
4. State one tuning change and its risk of false negatives.

## Hints
- (10m) Start from the existing `sigma/encoded_powershell.yml` and diff your rule
- (30m) A rule that matches everything is not a detection; check the benign event
- (60m) False positives belong in the rule description, not in silence.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: detection rule, query result, triage note.

Answer these report questions:
- what does the rule miss?
- what should happen on match?
- how would you test a change before production?

## Defensive takeaway
Every detection is a hypothesis with a test set. A rule without a benign negative test is an outage waiting to happen; a rule without a response recommendation is only noise.

## Concept check
logsource/selection/condition anatomy; false-positive register; 3-question quiz on rule testing.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
