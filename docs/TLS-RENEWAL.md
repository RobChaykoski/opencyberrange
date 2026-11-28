# TLS renewal

Status: **checked runbook.** The expiry is now automated; renewal itself stays
with the certificate source, because the origin and the public edge use
different certificates.

## What is deployed

| Host | Origin certificate | Valid until |
|---|---|---|
| Development | Self-signed, `CN=<dev-origin-ip>` | 4 November 2027 |
| Production | Self-signed, `CN=<prod-origin-ip>` | 7 February 2029 |

Both origins serve a self-signed certificate. Browsers see the certificate
presented by the public edge; that certificate is renewed by the edge provider
and is outside this repository. The origin certificate still matters: an
expired origin certificate breaks the proxy-to-origin hop even when the public
certificate is valid.

## Check

```bash
scripts/check-tls-expiry.sh --host 127.0.0.1 --port 443
scripts/check-tls-expiry.sh --host <public-host> --servername <public-host>
```

Exit codes: `0` valid, `1` inside the warning window (default 30 days), `2`
inside the failure window (default 14 days), expired, or unreachable. Override
the windows with `--warn-days` and `--fail-days`.

Run it from cron or a systemd timer and alert on any non-zero exit:

```ini
# /etc/systemd/system/ocr-tls-check.service
[Unit]
Description=Check the OpenCyberRange TLS certificate expiry

[Service]
Type=oneshot
WorkingDirectory=/opt/opencyberrange
ExecStart=/opt/opencyberrange/scripts/check-tls-expiry.sh --host 127.0.0.1
```

```ini
# /etc/systemd/system/ocr-tls-check.timer
[Unit]
Description=Daily OpenCyberRange TLS expiry check

[Timer]
OnCalendar=*-*-* 06:17:00
Persistent=true

[Install]
WantedBy=timers.target
```

Enable with `systemctl enable --now ocr-tls-check.timer`. Point the unit at the
real checkout; the path differs between development and production.

## Renewal: self-signed origin

1. Generate a replacement with the host name and validity you want:
   ```bash
   openssl req -x509 -newkey rsa:2048 -nodes -days 825 \
     -keyout certs/selfsigned.key -out certs/selfsigned.crt \
     -subj "/CN=<origin-host>/O=OpenCyberRange" \
     -addext "subjectAltName=IP:<origin-ip>"
   ```
2. Keep the key mode `600`; the certificate may be `644`.
3. `docker compose restart frontend`, then run the check and `nginx -t`.
4. Record the new expiry in `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`.

## Renewal: ACME at the edge

The edge provider renews the public certificate. Verify it from the host:

```bash
scripts/check-tls-expiry.sh --host <public-host> --servername <public-host>
```

If the provider does not renew automatically, enable its managed certificate
option or move the hostname to one that does. The origin check above stays in
place either way.

## Renewal: ACME on the origin

If an institution terminates ACME on the origin instead of the edge:

1. Install certbot and issue a certificate for the public name.
2. Point nginx at the issued files instead of `certs/selfsigned.*`.
3. Add a deploy hook that restarts the frontend container.
4. Enable `certbot.timer` (or the equivalent) and keep the expiry check as the
   independent alarm.

## After any renewal

- Run `scripts/check-tls-expiry.sh` and confirm the new date.
- Run `docker exec ocr-frontend nginx -t`.
- Confirm the platform still answers on `https://<host>/api/version`.
