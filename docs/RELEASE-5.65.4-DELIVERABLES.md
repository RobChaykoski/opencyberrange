# Release 5.65.4 deliverables

Date: 2026-12-05

A runtime patch: PostgreSQL 17, the event card extraction, the doctor script,
and the release-process fixes from the December debt review.

## What ships

| Change | Files |
|---|---|
| PostgreSQL **17** (digest-pinned) replaces 15, closing the CI/runtime gap | `platform/docker-compose.prod.yml`, `platform/docker-compose.dev.yml` |
| Event card extracted; upcoming and past share one component | `platform/frontend/src/components/EventCard.vue`, `CommunityEventsCalendar.vue`, `utils/url.js` |
| Doctor preflight, platform, and teaching checks | `scripts/doctor.py`, `docs/DEPLOYMENT-RUNBOOK.md` |
| Pre-commit lock gate for staged covered files | `scripts/check-lock-staged.py`, `.githooks/pre-commit` |
| Unmeasured contract settled: display helper renamed, `_rate` documented | `app/services/portfolio.py`, `tests/test_unmeasured_exports.py` |
| Ecosystem feeds for localization, tabletop, awareness, patching, identity | `docs/ECOSYSTEM-TOOLING-MAP.md` |
| December debt review | `docs/reviews/TECHNICAL-DEBT-2026-12-05.md` |

## PostgreSQL 17 upgrade

The database moved from `15.19` to `17`, 47 MB on production. CI already ran 17,
so the runtime is now the version the tests use.

Procedure, per host:

```bash
# 1. Dump (kept for rollback)
docker exec ocr-db pg_dump -U labuser -Fc labdb > ~/backups/pre-pg17.dump
# 2. Stop and remove the 15 volume
docker compose ... down
docker volume rm <project>_postgres_data
# 3. Deploy 5.65.4; PostgreSQL 17 initialises an empty cluster and Alembic runs
# 4. Stop the backend, restore the dump, start the backend
docker exec -i ocr-db pg_restore -U labuser -d labdb --clean --if-exists < ~/backups/pre-pg17.dump
```

Rollback: restore the same dump into a `postgres:15-alpine` container. The dump
was taken before the volume was removed, so no data depends on the upgrade
succeeding.

## Verification

| Check | Result |
|---|---|
| `pytest tests/test_unmeasured_exports.py` | 4 passed |
| Event card tests | 4 passed |
| `npm run build` | succeeded |
| `check:i18n` | PASS, 5,853 strings (down from 5,857) |
| `check-lock-staged.py` | fails on a stale lock, passes after refresh |
| `/health`, lab launch, Alembic | verified after each host upgrade |

## Not included

- No schema change. Alembic remains `0080_beginning_level_names`.
- No UI redesign; the event card split is a refactor with identical rendering.
- French and Spanish UI remain Release 6 scope.

## Deployment

Development and production run 5.65.3 when this patch is cut. Rollback is
`pre-v5.65.4` images plus the PostgreSQL dump.
