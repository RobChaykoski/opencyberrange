# Release 5.65.67 deliverables

Date: 15 December 2026

Evidence notebook rollout batch two.

## Changes

- Expanded the evidence notebook soft-gate rollout from the three pilot labs
  to **44 labs** by setting `analyst_finding_required: true` on 33 labs whose
  existing `assessment_criteria` already required a non-flag finding, report,
  or evidence artifact.
- Added regression tests asserting every opt-in lab requires the notebook, has
  report questions, stays within the submission model's section set, and has a
  non-flag rubric row.
- Updated `docs/LAB-SUBMISSION-OBJECT.md` and `docs/RELEASE-6-SCOPE.md` to
  record the rollout state and the remaining 180 flag-only labs.
- Refreshed the documentation map for the 5.65.66 deployment deliverables.

## Verification

- Backend: `988 passed, 666 skipped` (database-backed tests skip locally).
- Frontend: `267 passed`.
- Lab gates: `lint_labs.py --check` 0 errors / 0 warnings; 224 lab.yaml files
  validated against the schema; publication audit 0 findings; documentation map
  current.
- Release preflight: versions agree, lock signed by the release key, integrity
  manifest stable, all seven CI gates green on `729510a0`.

## Deployment

Production and development verified at `/api/version` `5.65.67` and `/health`
healthy, Alembic `0081_webauthn`. Production rollback images `pre-v5.65.67`
are present.
