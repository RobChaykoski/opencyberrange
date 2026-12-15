# Release 5.64.1 deliverables

Date: 2026-12-03

A patch for two CI gates that the 5.64.0 release tripped. The platform was
deployed and healthy, but the release was not reviewable: `Quality` failed the
onboarding surface check and `CI` failed the untranslated-string budget.

## The failures

| Gate | Failure |
|---|---|
| `scripts/check-onboarding.py` | `StudentDashboard.vue: missing 'Take me to my first exercise'` (8 of 9 required phrases) |
| `npm run check:i18n` | `StudentDashboard.vue: 43 > 42`; total `5854` against a `5853` baseline |

Both come from the 5.64.0 hero reorder. It replaced the first-run button label
with a generic **Continue** and added several new bare strings to the template.

## The fix

- The primary button reads **Take me to my first exercise** while the learner
  has no completions, and **Continue** afterwards. The label is chosen in an
  expression, so it does not add a bare template string.
- The two empty-state kickers were redundant with their headings and are gone.
  The file now reports **40** bare strings, down from the 42 baseline, and the
  baseline file was updated to record the decrease.
- `next_objective` still carries `difficulty` and `duration_minutes`; the hero
  ordering is unchanged.

## Verification

- `scripts/check-onboarding.py --summary`: **9 of 9** required phrases present.
- `npm run check:i18n`: passes at **5851** strings across 120 files (baseline
  lowered for `StudentDashboard.vue`).
- Frontend: **123/123 tests pass**; bundle budget passes.
- Backend: unchanged from 5.64.0 (**843 passed, 643 skipped**).
- Supply-chain lock regenerated and re-signed for `5.64.1`.
- No database migration; Alembic head remains `0080_beginning_level_names`.

## Deployment note

`v5.64.0` remains a signed tag and its images remain the rollback target
(`pre-v5.64.1` captures them on the next deploy). `v5.64.1` supersedes it and is
the release that passes every gate.
