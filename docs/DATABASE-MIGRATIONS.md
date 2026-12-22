# Database schema and Alembic migrations

Audience: operators upgrading a deployment, and reviewers answering change-
management or disaster-recovery questions. Current schema head:
**`0083_inline_schema_parity`** (revision `0083_inline_schema_parity`), which
consolidates the legacy inline startup schema block into the Alembic graph.
Previous heads added external credentials (`0082_external_credentials`),
passkeys (`0081_webauthn`), learner journeys, tickets, research requests,
evidence contracts, lab submissions, tenant RLS, auth lifecycle, and the long
revision chain documented in `platform/backend/alembic/versions/`. The runtime
role must not be a superuser, or PostgreSQL RLS is bypassed.

## Short version for operators

- **Back up before every upgrade.** The upgrade script takes a timestamped
  database dump and a schema-only dump before it changes the tree.
- **Migrations run automatically when the backend starts.** You do not normally
  run `alembic upgrade head` by hand.
- **Do not run two different platform versions against one database.** Finish
  the upgrade and health check before starting another version.
- **There is no supported `alembic downgrade` path.** To roll back, restore the
  pre-upgrade database backup and redeploy the previous release.
- **A migration does not delete learner data.** Destructive data changes require
  an explicit operator action (retention purge or account erasure).

## Database identities

The platform uses separate PostgreSQL identities so the runtime role cannot
bypass tenant RLS and so schema work is auditable:

| Identity | Purpose | Key attributes |
|---|---|---|
| `ocr_migrator` | Owns schema objects; runs Alembic migrations | `BYPASSRLS`, no `SUPERUSER`, no `CREATEDB` |
| `ocr_runtime` | Backend request traffic and background jobs | `NOBYPASSRLS`, no `SUPERUSER` |
| `ocr_reporting` | Cross-institution reporting | read-only, `BYPASSRLS` |
| `ocr_backup` | `pg_dump` and restore verification | read-only, `BYPASSRLS` |
| `ocr_audit` | Security, consent, and change-ledger review | read-only, selected tables, `BYPASSRLS` |

`DATABASE_URL` must use `ocr_runtime`; `MIGRATOR_DATABASE_URL` must use
`ocr_migrator`. Production refuses to start when the migrator URL is missing or
identical to the runtime URL, and it refuses to serve when the runtime role is a
superuser or has `BYPASSRLS`.

`BACKUP_DATABASE_URL` is optional and should use `ocr_backup` in production.
When it is unset, the admin **Create snapshot** action falls back to
`MIGRATOR_DATABASE_URL`, then to `DATABASE_URL`. It must not use the runtime
role when forced RLS is enabled: `pg_dump` fails on tables such as
`accommodation_events` because the runtime role cannot read every tenant row.

Create or refresh the roles after the first deployment of this release:

```bash
cd ~/opencyberrange/platform   # production
export OCR_DB_MIGRATOR_PASSWORD='...'
export OCR_DB_RUNTIME_PASSWORD='...'
export OCR_DB_REPORTING_PASSWORD='...'
export OCR_DB_BACKUP_PASSWORD='...'
export OCR_DB_AUDIT_PASSWORD='...'
bash ../scripts/bootstrap-db-roles.sh \
  -f docker-compose.prod.yml -f docker-compose.adopt.yml \
  -f docker-compose.override.yml
```

Development runs the same script from the repository root with no compose
flags. Store the passwords in the deployment `.env`; the bootstrap script reads
them from the environment and never writes them to the SQL file. Set the
reporting, backup, and audit URLs in the operator's backup/reporting tooling, not
in the backend container.

The bootstrap SQL is idempotent and can be re-run after an upgrade. It moves
existing tables, sequences, views, functions, and types to `ocr_migrator`, grants
runtime DML plus default privileges for future objects, and grants read access
to the reporting, backup, and audit roles.


## Restoring from a dump

Restore as the **object owner**, then re-apply role separation. Restoring as
`ocr_migrator` into a database whose schema already exists silently drops data:
the role cannot create objects in a fresh `public` schema or own `pgcrypto`, so
`COPY` steps fail while `pg_restore` still exits 0.

```bash
# 1. Stop writers
docker compose ... stop backend frontend
# 2. Recreate the database, owned by the superuser role
docker exec ocr-db psql -U "$POSTGRES_USER" -d postgres \
  -c "DROP DATABASE $POSTGRES_DB WITH (FORCE);" \
  -c "CREATE DATABASE $POSTGRES_DB OWNER $POSTGRES_USER;"
docker exec ocr-db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -c "CREATE EXTENSION IF NOT EXISTS pgcrypto;"
# 3. Restore with the owner
docker exec -i ocr-db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  --no-owner < backup.dump
# 4. Move ownership to the migrator and re-grant
cd platform && set -a && . ./.env && set +a
COMPOSE_PROJECT_NAME=opencyberrange bash ../scripts/bootstrap-db-roles.sh -f docker-compose.prod.yml
# 5. Start and verify counts, not just /health
```

`pg_restore` prints `errors ignored on restore` and exits 0. Treat any error line
as a failed restore and check row counts against the dump before starting the
application.

## What happens at backend startup

The schema step is ordered so migrations run once under a lock and before any
seeding or request handling:

1. **Advisory lock and `create_all`.** `_initialize_schema()` takes PostgreSQL
   advisory lock `20261110` with a 30-second `lock_timeout`, so two workers or
   replicas cannot race on DDL, then runs `Base.metadata.create_all`. This
   creates any missing table on a fresh database and on an existing one; it
   does not alter existing columns. Non-PostgreSQL test databases skip the lock.
2. **Alembic stamp or upgrade.** Immediately after `create_all`,
   `_stamp_or_upgrade_alembic()` runs under the schema advisory lock and passes
   the locked connection to Alembic:
   - no `alembic_version` row → `alembic stamp 0082_external_credentials`, then
     `alembic upgrade head` so the parity revision runs and repairs any missing
     legacy columns on an old catalog while remaining a no-op on a fresh
     `create_all` schema;
   - a row → `alembic upgrade head`, including `0083_inline_schema_parity` on
     databases still at `0082` or older.
3. **Startup continues.** Only then do settings/NICE/module seeding, integrity
   ledger, tenant RLS, RBAC, evidence guards, and the scheduler start. A
   migration failure fails closed in production via `_run_startup_step`; in
   development it is logged as a warning so a single-role workstation can still
   boot. Check the logs after an upgrade.

Revision `0083_inline_schema_parity` moved the legacy `ALTER TABLE` block out of
`app/main.py` into the migration graph. All its operations are catalog-checked
and idempotent, so it is a no-op on databases where the old startup block
already ran and repairs an older restore. Fresh databases created by
`create_all` are stamped at the legacy `0082` baseline and run `0083` as a
no-op before reaching head. **Alembic is now the only schema migration source;
do not add new `ALTER TABLE` statements to `app/main.py`.**

## Checking the schema version

```bash
docker exec ocr-db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -c "SELECT version_num FROM alembic_version;"
```

Expected after this release: `0083_inline_schema_parity`.

The upgrade verification script also checks for schema drift and reports it.

## Operator rules

| Situation | Action |
|---|---|
| Normal upgrade | Run `scripts/upgrade-from-backup.sh`; it backs up, updates, rebuilds, and verifies |
| Backend restarts | No manual migration; startup is idempotent |
| Two API replicas | Both may start; the advisory lock serializes them |
| Migration warning in logs (development) | Capture the log, check `alembic_version`, fix the migration, and restart |
| Need to roll back | Stop the stack, restore the pre-upgrade dump, redeploy the previous release |
| Fresh install | No manual step; startup creates and stamps the schema |
| Manual `stamp` | Only for recovery, with a backup and a written reason |

Do not run `alembic upgrade head` while the backend is serving traffic. The
startup path already does it under a lock; a second manual upgrade can race and
is not supported.

## Maintainer workflow for a new revision

1. Add the migration under `platform/backend/alembic/versions/` with a unique
   revision id and `down_revision` pointing at the current head. Make it
   idempotent and catalog-checked where it repairs older restores.
2. Do **not** add a matching inline `ALTER TABLE` to `app/main.py`; the test
   suite fails if inline startup DDL returns. Use an expand-then-contract
   approach for changes that may need a rollback window.
3. Test on a copy of a real database (or a simulated older catalog), not only
   an empty one, and test a fresh install as well.
4. Update this page and `.onboarding-docs/database/migrations.md` if the head
   changes; update the API/manual if a response contract changes.
5. Run `python scripts/check-alembic-safety.py`, `python scripts/export-openapi.py`
   if routes changed, the backend suite with `TEST_DATABASE_URL` set to a
   scratch database, and update/sign the supply-chain lock when committing.

## Compliance mapping

| Requirement | How this helps |
|---|---|
| Change management | Every schema change is a reviewed file with a revision id and a release note |
| Disaster recovery | The pre-upgrade dump and restore path are documented and exercised |
| Data minimisation / retention | Migrations add structure; they do not silently delete records |
| Auditability | `alembic_version`, startup logs, and the integrity ledger record what ran |
| Availability | The advisory lock prevents duplicate-DDL startup failures during rolling restarts |

## Limits

- The migration graph is not a substitute for a formal migration audit. A
  reviewer should read the revision files for the release they deploy.
- The startup step is not zero-downtime for every migration. A long index build
  can delay readiness; the health check will fail until it finishes.
- Production startup fails closed if the Alembic step fails. Development logs a
  warning and keeps booting for a single-role workstation; check the logs and
  the version table after every upgrade.
- Backups contain personal data and password hashes. Handle them as restricted
  data and apply the retention policy in
  `docs/PRIVACY-AND-DATA-DELETION.md`.
