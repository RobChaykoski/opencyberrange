# Release 5.65.5 deliverables

Date: 2026-12-05

A snapshot refresh plus the operations documentation from the PostgreSQL 17
upgrade and restore incident.

## Threat-awareness snapshot

Regenerated on development with `scripts/refresh-threat-snapshots.sh` against
DB-IP Lite 2026-12, then validated through the backend services before commit.

| File | Before | After |
|---|---|---|
| `threat-awareness.json` | 26 November, 152 countries, 519,293 observations | **5 December, 151 countries, 517,795 observations** |
| `ransomware-activity.json` | 26 November, 15 groups | **5 December, 15 groups** |

Top countries in the new snapshot: US 158,372 · IN 34,240 · DE 25,096 · GB
24,551 · RU 21,410. Ransomware groups moved as expected: `safepay` and
`pixelleaks` dropped out, `qilin`, `m3rx`, and `alduin` entered.

Privacy rules still hold: aggregates only, minimum bucket size 25, no address,
hostname, or attack path in the payload. The platform never fetches these feeds
at runtime; the snapshot ships in the image and is a reviewed artifact.

## Operations documentation

| Change | Files |
|---|---|
| Restore procedure: restore as the owner, then re-apply role separation; a restore that prints errors is a failed restore | `docs/DATABASE-MIGRATIONS.md` |
| 5.65.4 verification corrected with the restore incident and final counts | `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md` |
| Restore verification added to the debt register | `docs/reviews/TECHNICAL-DEBT-2026-12-05.md` |
| Doctor report/exit test | `platform/backend/tests/test_doctor.py` |
| Curriculum generator writes LF explicitly | `scripts/generate-curriculum-docs.py` |

## Verification

| Check | Result |
|---|---|
| Snapshot validation through backend services | `snapshot` mode, 151 countries, 15 groups |
| `pytest tests/test_doctor.py` | 3 passed |
| `generate-curriculum-docs.py --check` | PASS |
| `documentation_map.py --check` | PASS |
| `check-links.py --mkdocs` | PASS |

## Not included

- No schema change. Alembic remains `0080_beginning_level_names`.
- Development remains on 5.65.3 / PostgreSQL 15 until it moves to the platform
  layout.

## Deployment

Production runs 5.65.4 when this patch is cut. Rollback is `pre-v5.65.5`.
