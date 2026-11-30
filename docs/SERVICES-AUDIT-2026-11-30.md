# Services audit — 2026-11-30

Read-only audit of the production platform services after 5.63.10.

## Containers

| Service | Status | Restarts | CPU | Memory |
|---|---|---|---|---|
| `ocr-backend` | healthy | 0 | 5.4% | 789 MB |
| `ocr-frontend` | healthy | 0 | 0.0% | 17 MB |
| `ocr-db` | healthy | 0 | 0.0% | 214 MB |
| `ocr-valkey` | healthy | 0 | 0.5% | 25 MB |
| `ocr-docker-proxy` | up | 0 | 1.1% | 26 MB |
| `ocr-pg-gateway` | up | 0 | 0.0% | 4.5 MB |
| `ocr-redis-gateway` | up | 0 | 0.1% | 8 MB |
| `ocr-ha-sync` | up | 0 | 0.0% | 9.3 MB / 192 MB |
| `ocr-monitoring-node-exporter` | up | 0 | 0.0% | 25 MB |

Host: 61 GB RAM, 4.5 GB used, 57 GB available. Disk 46 GB free (76%), inodes 25%. No container restarts.

## Fast path

| Path | Status | Time |
|---|---|---|
| `/api/version` | 200 | 11–14 ms |
| `/health` | 200 | 6–7 ms |
| `/` | 200 | 6–7 ms |

nginx: config valid, `worker_processes auto`, `worker_connections 1024`.

## Database

| Metric | Value |
|---|---|
| `max_connections` | 200 |
| Connections | 1 active, 10 idle |
| Long-running queries (>30 s) | 0 |
| Cache hit | **99.97%** |
| Database size | 46 MB |
| Deadlocks (cumulative) | 5 |
| Dead tuples | max 71 (`lab_nice_metadata`) |

Top tables are small: integrity ledger 5.9 MB, security events 5.4 MB, metrics 3.3 MB.

**Pool sizing:** `DB_POOL_SIZE=20`, `DB_MAX_OVERFLOW=20`, 4 uvicorn workers → up to
160 connections against a 200 limit. Fine at pilot volume; before 20 concurrent
learners, reduce to 10/10 (80 max) or put PgBouncer in front.

## Cache

Valkey is healthy, 25 MB. The CLI requires authentication; no memory pressure
visible from the container. No eviction evidence.

## Finding 1 — HA sync (NFS mirror) is failing

`ocr-ha-sync` logs `sync failed backups` and `sync failed workbook` every
minute.

Evidence:

- The NFS mount is `rw`.
- The export is `/mnt/user/ocr-ha` from the NAS host.
- `touch /nfs/.ocr-probe` returns **Read-only file system**, as root and as the
  sync UID.
- `/nfs/backups/prod` is also mode `700`, so even a read-write export would need
  the mode corrected for the sync UID.

The server-side export is read-only.

**What is still protected.** The nightly `backup-production.sh` run is healthy:
it dumps, encrypts, and `rsync`s to the offsite backup host
every day at 03:15. The offsite copy for 2026-11-30 is present and recent. So
the database backups have an off-host copy independent of this failure.

**What is not protected.** The workbook volume is not in the backup script; its
only off-host copy is this NFS mirror. Learner workbook content currently has
no off-host copy.

**Action (NAS side):** export the `ocr-ha` share read-write to the platform host,
and allow UID 10001 / group `users` to write. Then:

```bash
docker exec ocr-ha-sync sh -c 'touch /nfs/backups/.probe && rm /nfs/backups/.probe'
docker logs --since 5m ocr-ha-sync | tail
```

Expect `sync failed` to be replaced by `synced backups` and `synced workbook`.

## Finding 2 — the weekly restore drill reports a false failure

The 2026-11-29 drill restored the dump successfully — every table matched except
`activity_events` (`live=1615 restored=1614`) — then exited `DRILL FAILED`.

`restore-drill.sh` counts the live table *after* restoring. `activity_events` is
append-only and grows continuously, so the live count is almost always at least
one higher than the dump. The drill therefore fails on a healthy restore.

Evidence that the restore itself is sound: `users`, `labs`, `courses`,
`course_enrollments`, `lab_completions`, `achievements`, and `review_requests`
all matched exactly.

**Fix:** for append-only tables, require `restored <= live` and `restored > 0`
instead of equality; keep exact equality for mutable tables. This is a
`restore-drill.sh` change, so it should land through the normal release, not as a
hand edit on production.

## Recommendations

1. **Fix the NAS export** (Finding 1). Database backups already reach
   `ocr-offsite`, but the workbook has no other off-host copy.
2. **Fix the restore drill's append-only comparison** (Finding 2) so the weekly
   check reports the truth; a permanently red drill trains operators to ignore
   it.
3. **Set container memory limits** at the next maintenance window: backend 2 GB,
   database 8 GB, frontend 256 MB, Valkey 512 MB. They are currently unlimited,
   so a leak or a runaway query can consume the whole host.
4. **Right-size the DB pool** before 20 concurrent learners: `DB_POOL_SIZE=10`,
   `DB_MAX_OVERFLOW=10`, or PgBouncer.
5. **Watch the HA sync:** the production watch now prints the failure count, so a
   read-only export cannot hide again.
6. Dead tuples are low; no vacuum action needed. The cumulative 5 deadlocks are
   not a current signal.
7. Keep 15 GB+ free for the next image build; disk is at 46 GB.

## Not covered

Load testing at 20 concurrent learners, a full NFS failover test, and Valkey
memory inspection with credentials.
