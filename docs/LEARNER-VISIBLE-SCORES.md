# Learner-visible scores

Status: **implemented for DNA, portfolio, readiness, competency views, and the
transcript PDF; regression-tested**. Exported CSV/formats and admin aggregates
continue to be audited as they change.

Release 6.0 requires that a learner never sees a low score where the honest
answer is **no evidence**.

## The rule

| State | What the learner sees |
|---|---|
| No evidence | **Unmeasured** or **No practice evidence yet**, never `0` |
| Evidence below the threshold | A score marked **provisional**, with the evidence count |
| Evidence at or above the threshold | A score, with the evidence count and coverage |

A zero is a measurement. Absence is not a zero.

## Where it applies

- Cyber DNA and the competency radar.
- The portfolio hero and skill bars.
- Role readiness dimensions.
- The competency taxonomy details.
- The instructor readiness panel, which uses **No evidence** for an empty axis.

The API keeps the score `null`; the client must not coerce it to `0`. Sorting may
use `score || 0` internally, but display may not.

## What changed

- `CareerAtlas.vue` shows **No practice evidence yet** when `overall` is null.
- `CyberDiscoveryPanel.vue` says **No practice score yet. This is unmeasured,
  not a zero.**
- `PortfolioPanel.vue` shows **practice score unmeasured** and omits the skill
  bar fill when a skill has no score.
- `InstructorReadinessPanel.vue` omits the bar fill and exposes
  `aria-valuetext="No evidence"`.
- `CompetencyTaxonomy.vue` omits a dimension bar when the dimension is null.

## Regression test

`platform/frontend/src/components/__tests__/CareerAtlas.test.js` mounts the
component with `overall: null` and asserts that `0/99` is absent and the
unmeasured text is present. It also asserts a real score still renders.

## Transcript PDF and profile report

`platform/backend/app/services/profile_report.py` now renders a **Competency
Evidence** section with a per-domain summary and evidenced competency rows.
`competency_score_label()` maps a missing score to **Not measured** and marks
provisional scores; `competency_transcript_rows()` keeps the evidence count and
never converts absence to zero. Competency evidence is included only when the
advanced DNA insights feature is enabled and `cyber_dna` consent is on;
otherwise the transcript states that competency evidence is not included.
The regression tests live in `tests/test_unmeasured_exports.py` (plus the
existing transcript endpoint test).

## Remaining audit

- Exported CSV/PDF competency rows in other reports.
- Admin and instructor aggregate exports.
- Any new component that formats a competency score.

A new score surface should add the same test before it ships.
