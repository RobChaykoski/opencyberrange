# Release 5.63.12 deliverables

Date: 2026-11-30

The Beginning Cybersecurity pathway, age-inclusive content, and the remaining
Pilot 2 presentation fixes.

## Beginning Cybersecurity

- Track renamed from `beginning-cybersecurity` to `beginning-cybersecurity`; name is
  "Beginning Cybersecurity".
- Levels 9-12 replaced by 1-4.
- 18 labs renamed to `beginning-cybersecurity-1-1` through `4-2`.
- Workbook chapters renamed `CH_BC01_RangeBox_Foundations` through
  `CH_BC04_Applied_Challenges`; workbook paths moved with them.
- Tester manifests, competency contracts, lab outcomes, NICE mappings, and
  curriculum data updated.
- Migration `0079_beginning_cybersecurity` renames the existing rows by id, so
  completions and evidence keep their history.

## Age inclusivity

- Learner-facing copy uses learner/instructor/support-person language. School,
  grade, teacher, classmate, trusted-adult, teen, kid, and student framing is
  removed from the pathway.
- `scripts/check-age-inclusive.py` joins the Quality workflow.
- `docs/AGE-INCLUSIVITY.md` records the rule and vocabulary.
- `docs/BEGINNING-PATHWAY-RENAME.md` records the mapping and the data-impact
  audit.

## Progression

- Each exercise depends on the one before it.
- The first exercise of each level depends on the previous level.
- Difficulty is beginner through level 2 and intermediate for the log review,
  challenge, defensive-evidence, and applied levels.
- `tests/test_beginning_pathway.py` enforces both.

## DNA and GPS impact

The 18 renamed labs have **0 competency-id or weight changes**. Four difficulty
labels changed to `intermediate`; no lab became `advanced`. DNA affinity uses
categories (unchanged) and neither old nor new track slug is in an affinity
track set. GPS and the radar use the stored competency mapping on each
completion, so existing data is unchanged.

## Other fixes

- Flagship role defined in the readiness panel, role switcher, Career Atlas
  page, and glossary.
- Capstone Builder surface treatment.
- Privacy notice and youth summary **Close** control.

## Verification

- 823 backend tests passed; frontend 119 passed and the production build
  succeeds.
- Documentation map, data dictionary, links, publication audit, manual build,
  age-inclusive check, and inclusive-language check pass.
- Alembic head `0079_beginning_cybersecurity`.
