# Release 5.65.69 deliverables

Date: 15 December 2026

Career GPS 2D charts.

## Changes

- Added `CareerGpsCharts.vue` to Profile → Career GPS, consuming
  `/api/navigation/position` and `/api/navigation/route/{role_id}`.
- **Position map:** territory counts (known / adjacent / unknown), evidence
  total, anchor role, and held competencies.
- **Route chart:** destination and weekly-pace selectors, gap-cost bars,
  duration band, and lab-per-gap list.
- **Transfer chart:** four pivot factor scores, transferred/retained/lost
  summary, banked competencies, and explicit unmeasured handling.
- Reuses the existing ECharts chunk; no new dependency. Accessible text
  alternatives, unmeasured states, and consent-off messaging included.
- Updated Release 6 scope status to Partial (2D); 3D constellation remains
  opt-in/lazy.

## Verification

- Backend: `989 passed, 666 skipped`; full DB-backed run previously `1650 passed,
  4 skipped` against scratch PostgreSQL.
- Frontend: full Vitest suite passed including 3 new Career GPS chart tests;
  ESLint 0 errors; a11y and i18n baselines passed.
- Docs/publication/lab gates passed; release preflight green.

## Deployment

Production and development verified at `/api/version` `5.65.69` and `/health`
healthy, Alembic `0081_webauthn`. Production rollback images `pre-v5.65.69`
are present.
