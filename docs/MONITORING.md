# Monitoring and the dead-man switch

Status: **mechanism shipped; the external endpoint is operator-provided.**

The platform exposes health (containers, `/api/version`, Alembic) and ships a
node-exporter on production, but nothing outside the host notices when the
whole host disappears. This page covers the local signals and the heartbeat
that closes that gap.

## What to watch

| Signal | Command | Fails when |
|---|---|---|
| Platform version | `curl -fsS http://127.0.0.1:8000/api/version` | Backend is down or restarting |
| TLS expiry | `scripts/check-tls-expiry.sh` | Certificate inside the warning/failure window |
| Egress containment | `scripts/harden-lab-egress.sh --audit` | A firewall rule is missing or an unexpected source was added |
| Database | `docker exec ocr-db pg_isready -U labuser` | PostgreSQL is not accepting connections |
| Heartbeat | `scripts/ocr-heartbeat.sh` | The local health check fails; no ping is sent |

## Dead-man heartbeat

`scripts/ocr-heartbeat.sh` pings a monitor URL **only when the local health
check passes**. If the platform dies, the pings stop and the monitor alerts.
That is the opposite of an alert-on-error check: silence is the failure.

```bash
export OCR_HEARTBEAT_URL='https://hc-ping.com/<uuid>'
export OCR_HEARTBEAT_LOCAL='http://127.0.0.1:8000/api/version'   # default
scripts/ocr-heartbeat.sh --dry-run
scripts/ocr-heartbeat.sh
```

Any URL that accepts a GET works (healthchecks.io, Better Stack, a self-hosted
`healthchecks`, or an internal collector). Keep the URL in the host
environment, not in the repository.

### systemd timer

```ini
# /etc/systemd/system/ocr-heartbeat.service
[Unit]
Description=OpenCyberRange dead-man heartbeat

[Service]
Type=oneshot
Environment=OCR_HEARTBEAT_URL=https://hc-ping.com/<uuid>
WorkingDirectory=/opt/opencyberrange
ExecStart=/opt/opencyberrange/scripts/ocr-heartbeat.sh
```

```ini
# /etc/systemd/system/ocr-heartbeat.timer
[Unit]
Description=Send the OpenCyberRange heartbeat every five minutes

[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=30s
Persistent=true

[Install]
WantedBy=timers.target
```

Enable with `systemctl enable --now ocr-heartbeat.timer`. Point the paths at the
real checkout; development and production differ.

## Suggested daily sweep

Run the cheap checks once a day and alert on any non-zero exit:

```bash
scripts/check-tls-expiry.sh --host 127.0.0.1
scripts/harden-lab-egress.sh --audit
docker exec ocr-db pg_isready -U labuser
```

The egress audit starts a privileged container and reads iptables; it changes
nothing. The TLS check needs `openssl`. Both exit non-zero on drift.

## Residual

- The monitor account and alert routing (email, SMS, on-call) are chosen by the
  institution; the repository cannot create them.
- `ocr-monitoring-node-exporter` is a host metrics exporter, not an alerting
  system. It needs a Prometheus or equivalent scraper to be useful.
- A monitor that pings from inside the same host does not detect a host-level
  failure. Use an external service or a second host.
