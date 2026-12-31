# Deployment runbook

Operational commands for the two deployed environments.

> **Placeholders.** Commands use `<prod-host-ip>`, `<dev-host-ip>`,
> `<npm-host-ip>`, `<public-ip>`, and `<...-host>`. Take the real values from the
> private deployment inventory, never from this repository. See
> [`PUBLICATION-METADATA-POLICY.md`](PUBLICATION-METADATA-POLICY.md).

> **Microsoft media and licences.** This repository does not contain Windows
> media or activation material. The institution supplies Microsoft evaluation
> or licensed media from a private artifact store. See
> [`MICROSOFT-LEGAL-NOTICE.md`](MICROSOFT-LEGAL-NOTICE.md) and
> [`WINDOWS-ARTIFACT-POLICY.md`](WINDOWS-ARTIFACT-POLICY.md).

**Current release:** `5.65.104` (signed tag `v5.65.104`, Alembic
`0083_inline_schema_parity`). The admin **System → Health → Release status**
panel compares the installed version with the latest GitHub release or tag.
The authoritative deployment state, including whether cutover has run, is in
[`PRODUCTION-DEPLOYMENT-STATEMENT.md`](PRODUCTION-DEPLOYMENT-STATEMENT.md).
Backup restore evidence is in
[`BACKUP-RESTORE-TEST.md`](BACKUP-RESTORE-TEST.md); sizing and topology are in
[`DEPLOYMENT-TOPOLOGY-AND-SIZING.md`](DEPLOYMENT-TOPOLOGY-AND-SIZING.md).

Production Compose sets `ENVIRONMENT=production`, `OCR_DEPLOYMENT_MODE=production`,
and `OCR_AUTHZ_STRICT=1`. Startup refuses a production-intended host with a
non-production environment, a missing strict-authorization flag, or a missing
`WG_ENCRYPTION_KEY`. Do not add an override that bypasses these guards.

| Environment | Address | Login / deploy user | Repository | Compose directory |
|---|---|---|---|---|
| Production | `<prod-host-ip>` / `https://<platform-host>` | `<deploy-user>` | `~/opencyberrange` | `~/opencyberrange/platform` |
| Development | `<dev-host-ip>` | `<dev-user>` | `~/opencyberrange` | `~/opencyberrange` |

The canonical repository is `RobChaykoski/opencyberrange`. Production tracks it
as `canonical/main`; its `origin` remote points at the same repository.

## Pull the reviewed tree

Production has two layouts. Check which one this host uses before updating:

```bash
cd ~/opencyberrange
test -f platform/docker-compose.prod.yml && echo in-place || echo split
```

### In-place `<platform-dir>` layout

This is the current production layout: the repository contains the deployable
`platform/` tree, and Compose runs from `platform/` with
`docker-compose.prod.yml`, `docker-compose.adopt.yml`, and
`docker-compose.override.yml`.

`scripts/deploy-updates.sh` targets the older split layout and fails here with
`docker-compose.yml not found`. Do not run it on this layout.

Run the in-place updater:

```bash
cd ~/opencyberrange
bash scripts/deploy-inplace.sh --dry-run
bash scripts/deploy-inplace.sh
```

It verifies the signed tag and supply-chain lock, takes a backup, tags rollback
images, rebuilds backend and frontend, rebuilds the wiki volume (including the
wiki-builder image, so the Markdown sanitizer is current), and verifies
`/api/version` and nginx. It does not need sudo when the deploy user owns the
checkout and is in the `docker` group.

The updater refuses while a lab network still has a running container. Error and
expired sessions can leave a network behind with nothing attached; those no
longer count. If it refuses, finish or stop the session rather than reaching for
`--force`.

A RangeBox change needs `docker build -t opencyberrange/rangebox:full RangeBox/`
on the host after the checkout; the platform deploy does not rebuild that image.

Manual fallback:

```bash
cd ~/opencyberrange
git fetch --tags origin
gpg --import docs/release-signing-key.asc
git verify-tag v5.65.104
git checkout --detach v5.65.104

python3 scripts/supply_chain.py --check \
  --signature supply-chain.lock.json.asc \
  --gpg-public-key docs/release-signing-key.asc \
  --gpg-fingerprint 68A817762C831475F00DB54E775050A4C4921814

cd platform
COMPOSE="docker compose --env-file .env \
  -f docker-compose.prod.yml \
  -f docker-compose.adopt.yml \
  -f docker-compose.override.yml \
  --project-name opencyberrange"

$COMPOSE build backend frontend
$COMPOSE up -d backend frontend
$COMPOSE --profile tools run --rm wiki-builder
```

Verify:

```bash
curl -sk https://localhost/api/version
docker ps | grep ocr-
docker exec ocr-frontend nginx -t
```

After the backend is healthy, run lab discovery so new or changed labs enter the
catalogue:

```bash
docker exec ocr-backend python /app/app/scripts/discover_labs.py
```

The command is idempotent. It creates new labs, updates changed ones, and leaves
the existing course assignments alone. Confirm the lab count and the new slug
before calling the deployment complete.

### Split layout

If the host has a root `docker-compose.yml` and deployed `backend/`/`frontend/`
directories, use the signed-tag script:

```bash
cd ~/opencyberrange
sudo bash scripts/deploy-updates.sh
```

The script fetches tags, checks the release public key against the pinned
fingerprint, verifies the signed tag, checks it out, and only then runs the
supply-chain check and applies the update. It builds the namespaced wiki with
the same one-shot `wiki-builder` service as production; a legacy root compose
receives a local `docker-compose.wiki-builder.yml` override. No root
`mkdocs.yml` is required.

For both layouts, do not `git pull` production directly; that bypasses the tag
gate. Tag rollback images and take a backup before rebuilding.

To inspect the target manually without applying it:

```bash
cd ~/opencyberrange
git fetch --tags canonical
latest=$(git tag --list 'v*' --sort=-v:refname | head -1)
echo "$latest"
git verify-tag "$latest"
git checkout --detach "$latest"
```

Development:

```bash
cd ~/opencyberrange
git pull --ff-only origin main
```

An unsigned `main` update is a development convenience. Production must use a
verified tag.

## Backend and frontend

### Rollback images

Tag the images used by the running containers before a rebuild:

```bash
cd ~/opencyberrange
bash scripts/tag-release-images.sh pre-<next-version>
```

The script reads each container's configured image reference and writes a
`pre-<next-version>` tag for it (`opencyberrange-backend:pre-…`,
`ocr-frontend:pre-…`). It fails if the image is no longer in the local store;
rebuild the deployed commit in that case. Docker's containerd image store can
collect the replaced image during a build even while its container is running,
so tag first. Run it before every production build.

Production compose files:

```bash
cd ~/opencyberrange/platform
docker compose \
  -f docker-compose.prod.yml \
  -f docker-compose.adopt.yml \
  -f docker-compose.override.yml \
  build backend frontend

docker compose \
  -f docker-compose.prod.yml \
  -f docker-compose.adopt.yml \
  -f docker-compose.override.yml \
  up -d backend frontend
```

Development uses the root compose files:

```bash
cd ~/opencyberrange
bash scripts/sync-dev-bind-mount.sh
```

The development backend is bind-mounted from `~/opencyberrange/backend`.
The frontend is baked into its image. After a pull, run the sync script instead
of copying files by hand. It copies backend and frontend source, the runtime
`software-integrity.json` manifest, makes `platform/labs` readable by the
backend UID, rebuilds the frontend image, and recreates only the
backend/frontend containers. Production bakes both into images and always needs
a rebuild.

If you pull manually on either host, also run:

```bash
docker run --rm -v "$PWD/platform/labs:/labs" alpine:3.19 chmod -R a+rX /labs
```

Otherwise `git` may recreate a modified lab file with the host umask (often
`660`) or the file may be owned by a different account, and the Software
integrity check will report that lab as unreadable. The container runs as root
only for this chmod; it does not mount anything else.

### Rebuild the workbooks after content changes

The Beginning Cybersecurity wiki must not ship OSINT or malware chapters. After pulling
content or changing `mkdocs-beginning.yml`, rebuild the wiki volume:

```bash
bash scripts/build-wiki.sh
```

Then confirm the Beginning Cybersecurity tree contains no `CH_OSINT*`, `instructor-owned`,
`linkedin.com/in/`, or `profile-qr.png` text. The repository check is:

```bash
python scripts/check-minor-safe.py
```

### Backup volume ownership

The `backups_data` volume must be writable by the backend UID `10001`. After a
fresh volume, a host migration, or a restore that recreates the volume:

```bash
docker exec -u root ocr-backend chown -R 10001:10001 /app/backups /workbook
```

Verify with:

```bash
docker exec ocr-backend sh -c 'touch /app/backups/.perm-test && rm /app/backups/.perm-test'
```

Without this, **Create snapshot** returns 500 with
`pg_dump: could not open output file ... Permission denied`.

## Prebuild lab images

New or changed labs must be built on the host. On-demand builds are disabled.

```bash
cd ~/opencyberrange
bash scripts/prebuild-labs.sh --lab <lab-slug> --force
```

Disk warning: production is below the 60 GB prebuild recommendation. Do not run
`docker image prune -a`; it would delete the prebuilt lab images.

## WireGuard client-pool route

Existing hosts:

```bash
sudo bash scripts/fix-wireguard-client-route.sh
```

The route is `10.255.0.0/16 dev wg0`, added at runtime and persisted in
`PostUp`/`PostDown`.

## Level quiz banks

The quiz runtime is part of the backend. Seed or update the Beginner quiz banks
inside the backend container:

```bash
docker exec -e PYTHONPATH=/app ocr-backend \
  python -m app.scripts.seed_level_quizzes
```

The script is idempotent and replaces the questions for each level while
leaving attempts intact.

## Health and status

```bash
curl -sk https://127.0.0.1/health
curl -sk https://127.0.0.1/api/version
docker ps --filter name=ocr-backend
docker logs --since 5m ocr-backend
```

From the operator workstation, refresh the documented status page:

```bash
python scripts/status-dashboard.py --config docs/status-hosts.json
```

## After a reboot and failover identity

A reboot must not leave the platform down because containerd lost a start race.
Install the boot units once on each application host:

```bash
sudo bash deploy/systemd/install-platform-units.sh --platform-dir <checkout>
systemctl status ocr-platform.service ocr-platform-watchdog.timer
```

If a host is still down after a reboot, the watchdog log says why:

```bash
journalctl -u ocr-platform-watchdog -n 50 --no-pager
docker ps -a --format '{{.Names}}\t{{.Status}}'
```

The admin UI answers "which instance is this?" without the optional HA
collector. Record the identity on each host:

```bash
sudo bash scripts/record-instance-identity.sh \
  --node prod --environment production --role primary
```

When one host serves in place of another, record the failover explicitly. The
admin UI then shows a red failover banner and an instance card in
**Admin → System → Health**:

```bash
sudo bash scripts/record-instance-identity.sh \
  --node dev --environment production --role primary \
  --expected-primary prod --mode failover --promoted-from prod
```

Clear the record when the primary returns:

```bash
sudo bash scripts/record-instance-identity.sh --clear
```

The identity is local state at `/etc/ocr-ha/identity.json`. It does **not**
promote a database, move traffic, or write replication state.

## Preflight and first-run checks

`scripts/doctor.py` reads the host and the running platform, then prints pass or
fail lines. It never reads learner data and never prints a secret.

```bash
python3 scripts/doctor.py --mode host       # before install: Docker, memory, disk, ports, time sync
python3 scripts/doctor.py --mode platform   # after install: API, database, version, containers, TLS
python3 scripts/doctor.py --mode teaching   # before class: entry page, login, catalogue
```

The exit code is `1` when a required check fails, so a deploy script can gate on
it. Warnings do not fail the run. Set `OCR_URL` for a target other than
`http://127.0.0.1:8000`.

## Lab egress isolation

`scripts/harden-lab-egress.sh` applies the host firewall policy that keeps lab
and RangeBox containers inside the sandbox:

- allowed: the lab ranges (`10.50/16`, `10.100/14`, `10.104/13`, `10.112/12`,
  `10.128/9`), the shared target network `10.150.0.0/24`, and QEMU guests on
  `172.30.0.0/16` (management ports 5700/5900/7100/8006/8004 dropped);
- blocked: the host LAN and platform containers (`172.16.0.0/12`), lab gateways
  (`.254`, including SSH and any host listener), the internet, and
  `169.254.0.0/16` metadata.

It writes to `DOCKER-USER` and a dedicated `OCR-LAB-INPUT` chain, and the
production crontab re-applies it at boot and every five minutes. Apply it
manually after a Docker/iptables change:

```bash
bash scripts/harden-lab-egress.sh
```

Verify from a lab network that the platform, host SSH, internet, and metadata
are blocked while a same-lab target remains reachable. Docker bridge isolation
still separates one lab from another; the firewall allows the lab ranges so
shared targets and routed exercises keep working. DNS through Docker's embedded
resolver remains a residual exfiltration path.

## Database connection budget

The supported single-worker shape needs enough pooled connections for the
concurrent admin Security Center panels and the HTTP security-event recorder.
Keep `DB_POOL_SIZE` and `DB_MAX_OVERFLOW` at **16 + 16** unless you have raised
PostgreSQL `max_connections`. The ceiling is
`(DB_POOL_SIZE + DB_MAX_OVERFLOW) * OCR_UVICORN_WORKERS`; it must stay below the
database limit minus reserved slots.

If the admin Security Center hangs and the backend log reports
`QueuePool limit ... reached`, restart the backend and verify:

```bash
docker exec ocr-db psql -U labuser -d labdb \
  -c "SELECT state, count(*) FROM pg_stat_activity GROUP BY state"
```

A healthy idle backend shows `idle` connections, not `idle in transaction`.

## Host health and package status

`scripts/collect-host-health.sh` writes the host OS/kernel, upgradable and
security package counts, reboot-required flag, and disk space to
`/app/backups/host-health.json` inside the backend container (via `docker cp`,
so no root or extra mount is needed). Production and development run it at boot
and every six hours from the deploy user's crontab. About → Platform maintenance
shows the result, including an **OS packages** row.

```bash
bash scripts/collect-host-health.sh
crontab -l | grep collect-host-health
```

The collector uses `apt list --upgradable`, which is read-only and runs without
root. Apply the packages in a maintenance window and reboot when the flag says
so; take a backup first.

## Backups

Production runs `scripts/backup-production.sh` daily at 03:15 UTC from the
deploy user's crontab. It writes a validated custom-format dump
(`ocr-backup-<stamp>.dump`), the erasure ledger, the platform `.env`, and a
SHA-256 file to `~/backups`, pruning only its own files after 14 days.

The local admin snapshot in `backups_data` is plaintext SQL. It contains
password hashes, sessions, and PII, so the host and that volume must be
encrypted at rest. The directory is mode `700`, snapshots are mode `600`, and
the download/delete endpoints require a recent re-authentication. See
[Backup security](BACKUP-SECURITY.md).

The cron sets
`BACKUP_REMOTE=ocr-offsite:/home/<dev-user>/backups/prod` and
`BACKUP_GPG_RECIPIENT=1082980711C1246F3601434C84F6ACCD1A0E0CB0`. The
`ocr-offsite` SSH alias on the production host uses
`~/.ssh/ocr_backup_ed25519`, whose public key is authorized on development.
Sensitive off-host files (dump, erasure ledger, platform env) are encrypted to
the **OCR Offsite Backup** key before transfer; production holds only the public
key, and the private key is kept in the release operator's keyring. The local
plaintext dump is retained for the weekly drill. Development is an interim
off-host target and must be replaced by institutional storage before it is
relied on for disaster recovery. Prune the off-host copy under the institution's
retention policy.

Restore from the off-host copy:

```bash
scp <dev-host>:/home/<dev-user>/backups/prod/ocr-backup-<stamp>.dump.gpg .
scp <dev-host>:/home/<dev-user>/backups/prod/ocr-backup-<stamp>.dump.sha256 .
gpg --decrypt --output ocr-backup-<stamp>.dump ocr-backup-<stamp>.dump.gpg
sha256sum -c ocr-backup-<stamp>.dump.sha256   # compare the hash only
```

Then restore into a scratch database and compare counts before touching live
data. Rotating the backup key requires importing the new public key on
production, updating `BACKUP_GPG_RECIPIENT`, and keeping the old private key
long enough to read existing off-host copies.

### Backup transports

Any combination of these can be set; each receives the encrypted set. Without
`BACKUP_GPG_RECIPIENT` the script refuses to copy off-host unless
`BACKUP_ALLOW_PLAINTEXT=1` is explicitly set.

| Variable | Transport | Notes |
|---|---|---|
| `BACKUP_REMOTE` | rsync over SSH | Current production path (`ocr-offsite:/home/<dev-user>/backups/prod`); SSH encrypts transit |
| `BACKUP_NFS_DIR` | NFS | Path to an **already mounted** directory. Prefer NFSv4 with Kerberos; the mounted filesystem must be writable by the deploy user |
| `BACKUP_SMB_URL` | SMB via curl | `smb://<backup-host-ip>/Backups/OCR-Export-Backup/` with `BACKUP_SMB_NETRC`; prefer SMB3 signing/encryption |
| `BACKUP_RCLONE_REMOTE` | Any rclone remote | S3/WebDAV/SFTP; use an rclone `crypt` remote or provider-side encryption |
| `BACKUP_COPY_CMD` | Custom executable | Receives each encrypted file path; the escape hatch for an institutional tool |

NFS/SMB/rclone all carry the same GPG-encrypted files, so transport encryption
is a second layer, not the only one. Mounting NFS/CIFS requires root and is done
by the host operator; the backup script itself never mounts anything.

For SMB, create `~/.ocr-smb-netrc` (mode 600):

```text
machine <backup-host-ip> login <service-account> password <secret>
```

and set `BACKUP_SMB_URL='smb://<backup-host-ip>/Backups/OCR-Export-Backup/'` plus
`BACKUP_SMB_NETRC="$HOME/.ocr-smb-netrc"` in the backup cron. The NAS copy
stays disabled until that service account is provided; the dev off-host copy
remains the active secondary target.

```bash
crontab -l | grep -E 'backup-production|restore-drill'
bash scripts/backup-production.sh          # run now
bash scripts/restore-drill.sh              # restore newest dump to a scratch DB
```

`restore-drill.sh` never touches the live database: it restores into a
`labdb_restore_drill_*` database, compares row counts for the core tables, and
drops it. Run it after installing or changing the timer, and before a release
that includes a migration. Copy `~/backups` off-host (set `BACKUP_REMOTE` to an
rsync target to do it from the script) so a host failure does not take the
database and its backups together.

## Monitoring

`scripts/monitor-deployment.sh` is the **local sensor**. It checks
`/api/version`, the backend health probe, the 8443 workbook origin, container
health, free disk, local and off-host backup age, and the TLS certificate's
30-day expiry window. It writes `~/.local/state/ocr-monitor/status.json` and logs
to `~/.local/state/ocr-monitor/cron.log`.

**This is not sufficient on its own.** If the host dies or the disk fills, the
script that would notice is on the same host. Production also needs:

- an external uptime check for `https://<platform-host>/api/version`;
- an external dead-man switch that alerts when this local monitor stops pinging;
- `HEARTBEAT_URL` (and optionally `HEARTBEAT_FAIL_URL`) in
  `~/.ocr-monitor.env` or `/etc/opencyberrange/monitor.env`;
- the `ocr-monitor.timer` systemd unit (5 minutes) or the equivalent cron entry;
- `EXPECT_PRIMARY=1` on the host that should be primary, so a recorded
  failover raises an alert while nobody is looking at the screen.

Health is for the external probe and the dead-man switch. The on-screen
instance card and failover banner are the at-the-screen signal.

See [Operations monitoring](OPERATIONS-MONITORING.md). The release gate is not
met until a stopped host produces an external alert.

Set `ALERT_WEBHOOK_URL` (Slack-compatible JSON `{"text": ...}`) and/or
`ALERT_COMMAND` (an executable that receives the failure message as its first
argument) in `~/.ocr-monitor.env` to receive failures. Without either, failures
are still visible in `status.json`, `last-failure.txt`, and `cron.log`.
`DISK_MIN_GB` and `BACKUP_MAX_HOURS` override the defaults in that file.

```bash
bash scripts/monitor-deployment.sh
cat ~/.local/state/ocr-monitor/status.json
cat ~/.local/state/ocr-monitor/last-failure.txt 2>/dev/null
```

## Regression checks

Run these from the operator workstation against a deployment. Each writes JSON
and screenshots to `UI_ARTIFACT_DIR` (default names vary by script).

| Check | Script | Needs |
|---|---|---|
| Deployment smoke | `scripts/ui-smoke.mjs` | `UI_BASE_URL`, `UI_SMOKE_TOKEN` or `UI_SMOKE_USERNAME`/`UI_SMOKE_PASSWORD` |
| Threat map and tools | `scripts/ui-tools-map-smoke.mjs` | `UI_BASE_URL`, `UI_SMOKE_TOKEN`; local mode uses `UI_MOCK_API=1` and a preview on port 4173 |
| Learning gating | `scripts/ui-learning-smoke.mjs` | `UI_BASE_URL`, `UI_USERNAME`, `UI_PASSWORD` |
| Exercise workspace | `scripts/ui-workspace-regression.mjs` | `UI_BASE_URL`, student and instructor credentials |
| Public verification | `scripts/ui-verify-public.mjs` | `UI_VERIFY_URLS` (public certificate URLs) |

`UI_PLAYWRIGHT_PATH` accepts a package name, a package path, or a `file://` URL.
On a workstation with Edge installed, set `UI_BROWSER_EXECUTABLE` to the Edge
executable and skip the Playwright browser download.

Backend unit tests for the release fixes:

```bash
cd platform/backend
python -m pytest tests/test_target_ip_reveal.py tests/test_lab_network_cleanup.py \
  tests/test_event_certificate_pdf_layout.py
```

Static checks used by CI:

```bash
python scripts/check-nginx-security-headers.py
python scripts/check-doc-assets.py
python scripts/check-links.py Manual-Lite docs Workbook --mkdocs
```

## Release 5.17 deployment notes

**Workbook origin (current, 5.63+).** The workbook is same-origin under
`/wiki/` on the host and certificate the proxy already serves. Do not expose or
advertise `:8443`: it bypasses the proxy and presents the container's
self-signed certificate, which HSTS makes impossible to bypass. A deliberate
split must be a **certified hostname** set in `wiki_origin`.

Release 5.17 adds the admin release indicator, RBAC/PBAC role editing and
Moves/Adds/Changes, the ATT&CK Navigator tool, the report-based DFIR pathway,
the external dataset registry, and the OWASP API/web/agentic validation
baseline. Before deploying:

1. Take a database backup and confirm the backup checksum and `.env` copy.
2. Confirm TCP **8443** reaches the frontend. Workbooks are served from
   `https://<host>:8443`; the CSP allows the workbook origin and the exact
   `https://mitre-attack.github.io` Navigator origin.
3. Leave `wiki_origin` empty to use the TLS frontend's derived
   `https://<host>:8443` split, or set it explicitly to override the split with
   another wiki hostname.
4. Build with `PLATFORM_VERSION=5.17.2` and confirm `/api/version`.
5. Let the backend apply migrations during startup and confirm `alembic current`
   reports `0083_inline_schema_parity` (head). Do not run
   `alembic upgrade head` by hand while the backend is serving.

Production compose build and deploy:

```bash
cd ~/opencyberrange/platform
docker compose -f docker-compose.prod.yml -f docker-compose.adopt.yml \
  -f docker-compose.override.yml build backend frontend
docker compose -f docker-compose.prod.yml -f docker-compose.adopt.yml \
  -f docker-compose.override.yml up -d backend frontend
docker exec ocr-backend alembic current
```

Verify `/api/version` reports `5.17.2`, `/health` returns 200, the admin
**Release status** panel reports **Up to date**, the 8443 workbook loads, and the
lab list still contains the expected 210 labs. Keep the previous image tags and
the pre-deploy database dump for rollback. See
[`RELEASE-5-PRODUCTION-READINESS.md`](RELEASE-5-PRODUCTION-READINESS.md).

## Release evidence

Record verification results in `docs/UI-VERIFICATION.md`. The repeatable
learning smoke is `scripts/ui-learning-smoke.mjs` (quiz visibility and level
certificates).
