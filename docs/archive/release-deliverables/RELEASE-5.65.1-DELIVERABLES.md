# Release 5.65.1 deliverables

Date: 2026-12-05

A documentation-only patch. No application code, schema, or configuration
changed; the platform behaviour is identical to 5.65.0. The release exists
because workbook and documentation content is baked into the frontend image, so
these changes only reach a host through a signed tag and a rebuild.

## What ships

| Change | Files |
|---|---|
| Curriculum inventory regenerated; `BEG03` and `BEG04` now read `intermediate` as the manifest already said | `Workbook/CURRICULUM.md` |
| Consolidated review recorded with a verified status table at 5.65.0 | `docs/reviews/CONSOLIDATED-REVIEW-2026-12-05.md` |
| ICTC skills taxonomy extracted (11 categories, 451 skills) and crosswalked to the competency taxonomy | `docs/research/ICTC-SKILLS-TAXONOMY.md`, `docs/research/ictc-skills-taxonomy/` |
| CyberTitan partnership proposal | `docs/CYBERTITAN-PARTNERSHIP.md` |
| Responsible AI teacher professional-development module | `docs/curriculum/RESPONSIBLE-AI-TEACHER-MODULE.md` |
| Responsible AI practice exercise (Exercise 1.4) and six OWASP LLM quiz items | `Workbook/CH_AI01_AI_Foundations/05_Responsible_AI_Practice.md`, `mkdocs-ai.yml`, `certification-question-banks.yaml` |
| i18n implementation plan and fr-CA labels for the 25 core glossary terms | `docs/I18N-IMPLEMENTATION-PLAN.md`, `curriculum-glossary.yaml` |

## Why a release instead of a doc push

`Workbook/` is rendered into the frontend image. Editing it on the host would
break the signed supply chain and the integrity manifest. The patch follows the
same path as 5.64.1.

## Verification at tag time

| Check | Result |
|---|---|
| `generate-curriculum-docs.py --check` | PASS |
| `documentation_map.py --check` | PASS, 420 documents |
| `check-links.py --mkdocs` | PASS, 1,370 Markdown files |
| `check-lab-counts.py` | PASS, 9 computable counts |
| `check-inclusive-language.py` | 0 findings |
| `pytest tests/test_certification_quiz.py` | 9 passed |
| Question bank integrity | 164 questions, 164 unique ids; all references HTTPS |

The full backend suite, frontend suite, and security workflows run in CI on the
tag; this page is not a substitute for that result.

## Not included

- No database migration. Alembic remains `0080_beginning_level_names`.
- No change to API routes, authorization, tenancy, or lab runtime.
- No French UI. The plan and glossary labels are groundwork; the localization
  wave remains Release 6 scope.

## Deployment

Development and production both run 5.65.0 at the time of writing. Rollback is
rebuilding `v5.65.0`; no data rollback is required because nothing in this patch
touches the database.
