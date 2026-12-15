# Release 5.65.10 deliverables

Date: 6 December 2026

A reliability and honesty release. It fixes the boot path that left production
down after a reboot, makes the serving instance visible in the admin UI, and
records what the optional HA stack is actually doing.

## Boot: a cold start no longer leaves the stack down

On 6 December the production host rebooted at 18:45. containerd exceeded
systemd's default start timeout while opening boltdb, `docker.service` failed,
and `ocr-platform.service` / `ocr-compose-up.service` dependency-failed with
`Requires=docker.service`. Docker recovered minutes later and the containers
with `restart: unless-stopped` came back, but the platform's oneshot unit never
retried and its containers did not exist. The site stayed down until an operator
ran Compose by hand.

The release adds:

- `scripts/ensure-platform.sh` — waits for `dockerd` (default 300 s), detects the
  `platform/` or legacy split layout, and runs `docker compose up -d --wait` only
  when the API or an expected container is missing. It never deletes a volume,
  restores a backup, or changes the release.
- `deploy/systemd/ocr-platform.service` — weak `Wants=docker.service`, so a slow
  containerd cannot dependency-fail the unit before it can wait.
- `deploy/systemd/ocr-platform-watchdog.service` and `.timer` — reconcile every
  two minutes, including two minutes after boot.
- `deploy/systemd/containerd-timeout.conf` — raises the containerd start timeout
  to 300 seconds.
- `deploy/systemd/install-platform-units.sh` — renders the units for the
  checkout path, installs the containerd drop-in, disables the superseded
  `ocr-compose-up.service`, and enables the timer.

**The units still need one privileged install on each host.** The deploy user
cannot write `/etc/systemd/system`:

```bash
sudo bash deploy/systemd/install-platform-units.sh \
  --platform-dir /home/<deploy-user>/opencyberrange
```

Until that runs, the release is deployed but the boot watchdog is not active.

## Failover identity: the admin UI says which instance is serving

The optional HA collector may not be installed, so the platform now records a
local deployment identity:

- `/etc/ocr-ha/identity.json`, written by
  `scripts/record-instance-identity.sh --node <name> --role primary|standby
  [--mode failover --expected-primary <name>]`;
- `OCR_INSTANCE_*` environment variables, passed through
  `platform/docker-compose.prod.yml`;
- a hostname fallback (the production Compose file mounts `/etc/hostname` at
  `/host/hostname`, read-only).

`GET /api/admin/system/identity` returns the snapshot to admins.
**Failover is never inferred**: a host is only shown as a failover when the
operator records it. The admin UI gets:

- an always-visible **This instance** card in **Admin → System → Health**;
- a red **Failover instance** banner on every page for admins;
- an **Instance** row in the plain-language system status.

## Off-screen alerting

`scripts/monitor-deployment.sh` now reports the instance identity in its failure
message and raises `failover-instance=<node>` when `EXPECT_PRIMARY=1` and the
host is recorded as a failover. Health stays a probe for external monitoring;
the UI is the at-the-screen signal.

## Authentik RBAC verified, access gate closed

The live integration was checked end to end:

- OIDC provider 2 (`TrailGuard Authentik`), client ID and
  `https://<platform-host>/api/auth/sso/oidc/2/callback` match Authentik;
- Authentik's default `profile` scope emits `groups`; OCR reads it from the ID
  token;
- live roles: `test-instructor` → `instructor`, `test-learner` → `student`;
- the `OpenCyberRange` application had **zero policy bindings**, so any
  Authentik user could auto-provision as a student. It is now bound to
  `swocts-learners` and `swocts-instructors` with `policy_engine_mode: any`;
- `swocts-platform-admins` remains the Grafana admin group. OCR admin is
  local-only and `swocts` keeps password login enabled.

## HA findings recorded, not hidden

- The PostgreSQL standby is **not replicating**: the primary has no `replicator`
  role and no replication line in `pg_hba.conf`; the standby fails with *no
  pg_hba.conf entry for replication*. TCP reaches the gateway and the passwords
  match.
- Valkey Sentinel promoted production during the restore and left both hosts
  reporting `role:master`. The sentinel was stopped to prevent further
  cross-host promotion; the cache pair needs a proper topology or removal.
- Development was never a failover instance. Its `ocr-db-standby` is an orphaned
  replica of production's gateway.

## Deployment verification

| Check | Result |
|---|---|
| `/api/version` | `5.65.10` on production and development |
| `/health` | `healthy`, database up |
| PostgreSQL | **17.12** |
| Alembic | **`0080_beginning_level_names`** |
| Data | 73 users, 223 labs, 146 completions, 1,731 activity events |
| Rollback | `opencyberrange-backend:pre-v5.65.10`, `ocr-frontend:pre-v5.65.10` |
| CI | CI, Quality checks, CodeQL, Trivy, Scorecard, and Security delta review green on the tagged commit |

## Tests

- 874 backend tests passed; 645 skipped for the missing test database.
- 131 frontend tests passed, including six new instance/failover cases.
- Supply-chain lock (898 files) and the integrity manifest regenerated; the
  manifest hash is stable across runs.
- OpenAPI export, API manual, link check, publication audit, and documentation
  map all pass.

## Supersedes

`v5.65.9`.

Superseded by `v5.65.11`, which rejects a container-ID host name. Everything else
in this release remains current.
