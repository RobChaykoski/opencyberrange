# Host units

## Boot units and the platform watchdog

A cold boot can lose the containerd start race. When containerd times out,
`docker.service` fails, and every unit with `Requires=docker.service` fails with
it. `restart: unless-stopped` does not help when the containers do not exist,
so the stack stays down until someone runs Compose by hand.

The boot units make that recovery automatic and visible:

| Unit | What it does |
|---|---|
| `ocr-platform.service` | Starts the stack once, waiting for `dockerd` instead of dependency-failing. |
| `ocr-platform-watchdog.service` | Runs the same idempotent ensure script from the timer; it waits for Docker itself instead of queuing behind `docker.service`. |
| `ocr-platform-watchdog.timer` | Every two minutes on the calendar; a missed run is caught up after boot. |
| `containerd-timeout.conf` | Raises the containerd start timeout to 300 seconds. |

Install on each application host from the release checkout:

```bash
sudo bash deploy/systemd/install-platform-units.sh \
  --platform-dir /home/ocr/opencyberrange

# Preview the rendered units without touching the host:
bash deploy/systemd/install-platform-units.sh --dry-run
```

The units call `scripts/ensure-platform.sh`, which selects the `platform/`
layout or the legacy split layout, waits for Docker, and only runs
`docker compose up -d --wait` when the API or an expected container is missing.
It never deletes a volume, restores a backup, or changes the release.

Check it:

```bash
systemctl status ocr-platform.service ocr-platform-watchdog.timer
journalctl -u ocr-platform-watchdog -n 20 --no-pager
```

## Record the deployment identity

The admin UI shows which instance is serving traffic and raises a failover
banner. Record the identity on each host:

```bash
# Normal primary:
sudo bash scripts/record-instance-identity.sh \
  --node prod --environment production --role primary

# A host serving in place of the primary:
sudo bash scripts/record-instance-identity.sh \
  --node dev --environment production --role primary \
  --expected-primary prod --mode failover \
  --promoted-from prod --note "Promoted after the prod host failed to boot."
```

The file is `/etc/ocr-ha/identity.json`; `OCR_INSTANCE_FILE` overrides the path.
Environment variables (`OCR_INSTANCE_NODE`, `OCR_INSTANCE_ROLE`,
`OCR_INSTANCE_MODE`) are also read. Remove the failover record when the primary
returns:

```bash
sudo bash scripts/record-instance-identity.sh --clear
```

The optional HA collector is separate. When it is not installed, the admin card
still shows the local identity and says so.

## Scheduled database integrity checks

These units run the read-only OpenCyberRange integrity checks once a day and
write the evidence outside the database.

### Install

Run the installer from the checkout. It copies a stable wrapper to
`/usr/local/lib/ocr/db-integrity-check.sh`, writes the checkout path and lock
into `/etc/opencyberrange/integrity.env`, installs the units, records hashes in
`/etc/opencyberrange/integrity.state`, enables the timer, and runs one check:

```bash
sudo bash deploy/systemd/install-db-integrity.sh --platform-dir /home/ocr/opencyberrange
```

Keep the signing key out of the checkout and set it before (or after) install:

```bash
sudo install -d -m 700 /etc/opencyberrange
sudo sh -c 'umask 077; printf "DB_INTEGRITY_KEY=%s\n" "$(openssl rand -hex 32)" > /etc/opencyberrange/integrity.env'
```

Preview with `--dry-run`. The unit never reads the checkout, so a redeploy that
moves or removes the checkout does not change what runs, and `/etc` survives it.
If an older host still has a cron entry for the wrapper, remove it in the same
pass (a backup is written under `/root`):

```bash
sudo bash deploy/systemd/install-db-integrity.sh \
    --platform-dir /home/ocr/opencyberrange \
    --remove-cron --cron-user ocr
```

Verify the setup:

```bash
systemctl list-timers ocr-db-integrity.timer
sudo systemctl status ocr-db-integrity.service
ls -l /var/lib/ocr-integrity/
bash scripts/check-db-integrity-host.sh
```

`scripts/check-db-integrity-host.sh` compares the installed wrapper and units
against the recorded hashes, then checks the last run age, the seven-day run
count, the evidence directory, and clock synchronisation. It also compares the
installed wrapper with the checkout recorded at install time and reports
`integrity-wrapper-stale` when a release changed the wrapper without
reinstalling. It exits `0` healthy, `1` on an issue, and `2` when the timer is
not installed. `monitor-deployment.sh` and `verify-upgrade.sh` call it, so a
disabled timer, a replaced unit, a stale wrapper, or a missed run becomes an
alert instead of silent drift. Set `INTEGRITY_TIMER_REQUIRED=1` where the timer
is mandatory.

## What it runs

- `--quality` — data-quality audit; a critical finding fails the unit.
- `--ledger` — append-only ledger chain; a broken chain fails the unit.
- `--checksum` — table checksums and database fingerprint.
- On Sunday (ISO weekday 7): a signed manifest when `DB_INTEGRITY_KEY` is set.

The wrapper is installed as `/usr/local/lib/ocr/db-integrity-check.sh` (source:
`scripts/db-integrity-check.sh`). It uses `flock`, so a manual run cannot overlap
the timer.

## Evidence retention

Evidence is written to `/var/lib/ocr-integrity` by default and pruned after 90
days. Copy it to a separate host or backup target. A manifest stored only on the
database host is not tamper evidence.

The admin portal's **System → Integrity** tab shows the live ledger summary.
Full chain, checksum, and quality verification stay on this host schedule.

## Alerting

The service uses `OnFailure=ocr-db-integrity-alert@%n.service`. The shipped
alert unit writes to syslog; replace its `ExecStart` with your monitoring
webhook or point your existing alerting at `ocr-db-integrity.service`.

## Overrides

The wrapper honours:

| Variable | Default | Meaning |
|---|---|---|
| `OCR_PLATFORM_DIR` | parent of the script | Checkout containing `scripts/database_integrity.py` |
| `OCR_BACKEND_CONTAINER` | `ocr-backend` | Backend container name |
| `OCR_INTEGRITY_EVIDENCE_DIR` | `/var/lib/ocr-integrity` | Evidence output |
| `OCR_INTEGRITY_RETENTION_DAYS` | `90` | Evidence retention |
| `OCR_INTEGRITY_MANIFEST_DAY` | `7` | ISO weekday for the signed manifest |
| `OCR_INTEGRITY_LOCK` | `/run/ocr-db-integrity.lock` | Single-run lock |
| `DB_INTEGRITY_KEY` | unset | HMAC key for signed manifests |
