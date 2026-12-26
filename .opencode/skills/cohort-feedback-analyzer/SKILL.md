---
name: Cohort Feedback Analyzer
description: "Use to analyze student and instructor feedback alongside observed failures from a cohort test. Turns qualitative feedback and timing/telemetry data into privacy-safe, evidence-backed themes, separates verified defects from subjective friction, and recommends prioritised fixes without exposing learner PII."
---

# Cohort Feedback Analyzer

Analyze what real cohort participants experienced and connect it to observed
platform behaviour. Do not replace testing evidence with opinion, and do not
expose individual learner data.

Read `../cohort-test-orchestrator/references/findings-schema.md` and express
verified/suspected defects in that schema. Subjective themes may use the lighter
template at `references/feedback-triage-template.md`.

## Inputs

- First-time user test timing sheets (see `scripts/first_time_user_test.py` and
  `docs/research/first-time-user-test/` if present).
- Cohort/test session notes, support requests, observed failures, and
  screenshots collected with consent and synthetic/approved data.
- Platform friction/usage reports: `scripts/lab_friction_report.py`,
  `scripts/pilot-metrics.py`, `scripts/lab_telemetry.py`,
  `scripts/analytics-scale-proof.py` where applicable.
- Findings and evidence from
  `../cohort-test-orchestrator/references/findings-schema.md`.

## Privacy and ethics rules

1. Use aggregate results; never publish names, emails, student IDs, or small
   cells that identify a person.
2. Do not diagnose participants or infer sensitive traits. Measure task
   success, time, assistance, errors, and usability friction.
3. No keystroke logging, screen recording, or extra telemetry without explicit
   consent and retention limits.
4. Distinguish **verified platform defect** from **subjective preference** and
   **environment/participant factor**. Do not blame a learner for an interface
   failure.
5. Report n, distribution (median/p90 or range), and comparison baseline; avoid
   a single hero number or public ranking.

## Analysis workflow

1. **Normalize**: deduplicate notes; map each observation to journey phase
   (registration/login, onboarding, first lab, RangeBox, workbook, flag,
   evidence, instructor/admin) and role.
2. **Quantify**: compute task success, time to first lab, provisioning
   failures, assistance requests, abandon points, and usability friction from
   timing sheets using `scripts/first_time_user_test.py --json` when available.
3. **Code themes**: group by root cause (navigation, wording, missing feedback,
   performance, reliability, accessibility, documentation, content). Count
   frequency and severity across participants; keep representative quotes
   anonymized.
4. **Link evidence**: for each theme, cite observed failures/tests/artifacts.
   Themes without runtime evidence are labelled suspected or preference.
5. **Prioritise**: map to P0-P3 and recommend minimal fixes, owners, and
   validation tests. Flag conflicting feedback and note which alternative is
   safer for the "grade-school simple, PhD-capable" principle.
6. **Close the loop**: record what will be fixed, deferred, or accepted, and
   whether another usability test is needed.

## Acceptance targets to report against

- New students reach first lab without instructor intervention.
- Task success and time to first lab across experience levels.
- Provisioning failure rate and assistance requests.
- No critical accessibility barrier in essential workflows.
- Zero unresolved P0 defects before cohort.

## Report format

1. Scope, participants/personas (aggregate only), date, collection method,
   consent/retention note.
2. Quantitative summary: n, success, median/p90 time to first lab, failure
   counts, assistance requests.
3. Themes table: theme, role/phase, frequency, verified vs suspected, linked
   findings/evidence, recommended correction.
4. Prioritised actions mapped to P0-P3 and acceptance gates.
5. Limitations, small-n caveats, and not verified.
