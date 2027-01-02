# BunkerWeb edge WAF (optional evaluation)

Status: **opt-in prototype** (January 2027). The platform does not require this
stack and ships it in `deploy/bunkerweb/` only as a reviewed compose file,
environment template, and operator runbook. Nothing in the platform links,
imports, or redistributes BunkerWeb code.

BunkerWeb is an open-source web application firewall and reverse proxy built on
NGINX with ModSecurity and the OWASP Core Rule Set (CRS). This page explains the
evaluation position, how to run the edge beside an existing platform, what to
verify, and how to cut over or remove it.

## Why an optional edge WAF

The platform already sets security headers, CSP, cookies, crawler blocking,
rate limits, authorization checks, tenant isolation, and request-size limits at
its own edge (`platform/frontend/nginx-ssl.conf`) and backend. Those controls
remain the authority. A WAF in front adds:

- a second, generic rule layer for malformed requests and common injection
  signatures (ModSecurity CRS);
- an inventory of alert-only events that can be reviewed and promoted to
  blocking decisions after tuning;
- a teaching artifact for the WAF and reverse-proxy exercises.

It also adds a new failure mode: a security platform receives *intentionally
hostile-looking* payloads from its own labs (SQL injection, XSS, directory
traversal, encoded payloads, large imports, long-lived VNC WebSockets). A WAF
must therefore start in detect-only mode and be tuned against realistic
platform traffic before it blocks anything.

## Licence and redistribution position

- BunkerWeb is licensed under **AGPL-3.0**. The platform is under PolyForm
  Noncommercial 1.0.0 and does not link BunkerWeb into its application code.
- The optional stack pulls the unmodified official image by tag and digest at
  runtime. No BunkerWeb source, binary, rules, or documentation is copied into
  this repository.
- If you modify BunkerWeb and offer it as a network service, AGPL-3.0 requires
  you to offer its corresponding source to remote users. Keep modifications in
  your own fork and record the source offer here or in your deployment notes.
- BunkerWeb is a trademark of its maintainers. OpenCyberRange is not affiliated
  with or endorsed by the BunkerWeb project.
- Upstream: <https://github.com/bunkerity/bunkerweb> (pinned release `1.6.20`).
  Documentation: <https://docs.bunkerweb.io/1.6.20/>.

## Architecture

```text
client ──HTTPS/HTTP──> ocr-bunkerweb (deploy/bunkerweb)
                         ├── ModSecurity + CRS (detect by default)
                         ├── security headers / crawler-independent edge
                         └── HTTPS upstream (certificate not CA-verified)
                                 │  Compose network: opencyberrange_default
                                 ▼
                         frontend:443 (ocr-frontend, platform edge)
                                 │
                                 ▼
                            backend / wiki / API
```

The WAF stack has two services:

| Service | Role | Network |
|---|---|---|
| `bunkerweb` | NGINX + ModSecurity instance; hardened read-only container | `ocr-bw-universe` (API/scheduler) and `ocr-edge` (platform bridge) |
| `bw-scheduler` | Generates and pushes NGINX/ModSecurity configuration through the instance API | `ocr-bw-universe` only |

`ocr-bw-universe` is a fixed `172.31.240.0/24` network. The scheduler talks to
the BunkerWeb API on that network using a shared bearer token
(`BUNKERWEB_API_TOKEN`); the API allowlist only accepts that subnet and
loopback. The WAF joins the platform's existing bridge as an external network,
so no host networking, Docker socket, or published platform-internal port is
needed.

## Files

- [`deploy/bunkerweb/docker-compose.yml`](../deploy/bunkerweb/docker-compose.yml)
  — digest-pinned BunkerWeb and scheduler services, resource ceilings, read-only
  root filesystem, dropped capabilities, log rotation, fixed internal network.
- [`deploy/bunkerweb/.env.example`](../deploy/bunkerweb/.env.example) — required
  hostname, token, network name, upstream URL, and safe evaluation defaults.
- [`deploy/bunkerweb/README.md`](../deploy/bunkerweb/README.md) — short start
  and log commands.

## Start beside the platform (no traffic cutover)

The default host ports are `18080` (HTTP) and `18443` (HTTPS), so the existing
platform frontend keeps `80`, `443`, and `8443` unchanged.

```bash
cd deploy/bunkerweb
cp .env.example .env
# Edit .env:
#   SERVER_NAME=<your real public hostname>
#   BUNKERWEB_API_TOKEN=$(openssl rand -hex 32)
#   OCR_NETWORK=opencyberrange_default   # confirm with: docker network ls
docker compose --env-file .env up -d
docker compose --env-file .env ps
docker compose --env-file .env logs --tail=100 bunkerweb bw-scheduler
```

If the platform uses another Compose project name (for example a development
checkout), set `OCR_NETWORK` to that project's `*_default` bridge and point
`OCR_UPSTREAM` at its frontend service. On a host where the frontend is not
reachable as `frontend` on that network, set `OCR_UPSTREAM` to the service name
and port that is.

### Verification

From the Docker host, force the hostname and port rather than relying on DNS:

```bash
# The WAF answers on its evaluation port with the platform page or redirect.
curl -kI --resolve "${SERVER_NAME}:18443:127.0.0.1" "https://${SERVER_NAME}:18443/"

# Missing or wrong Host header is rejected while DISABLE_DEFAULT_SERVER=yes.
curl -kI --resolve "wrong.example:18443:127.0.0.1" "https://wrong.example:18443/" || true

# Platform API still answers through the WAF; the public scheme is https.
curl -kfsS --resolve "${SERVER_NAME}:18443:127.0.0.1" \
  "https://${SERVER_NAME}:18443/api/version"

# A benign ModSecurity probe is logged in detect mode, not blocked.
curl -kI --resolve "${SERVER_NAME}:18443:127.0.0.1" \
  "https://${SERVER_NAME}:18443/?q=%27%20OR%201%3D1--"
```

Expected behaviour:

- `/api/version` returns the platform version JSON.
- A browser session can log in, open a workbook, launch a RangeBox/noVNC
  session, and upload a workbook or backup snapshot.
- In detect mode the probe appears in BunkerWeb/ModSecurity logs without a
  `403` response. In block mode the probe returns BunkerWeb's `403` page.

Check that platform responses still carry exactly the platform CSP and security
headers (`curl -kI`), and that WebSocket upgrades reach the backend (a closed or
auth-failed WebSocket is expected without a ticket; an immediate `400`/`426`
from the proxy is not).

## Platform settings that matter

The scheduler environment in `deploy/bunkerweb/docker-compose.yml` deliberately
keeps overlapping BunkerWeb controls off:

| Setting | Value | Reason |
|---|---|---|
| `USE_REVERSE_PROXY`, `REVERSE_PROXY_URL`, `REVERSE_PROXY_HOST` | `yes`, `/`, `https://frontend:443` | The platform frontend redirects HTTP→HTTPS, so proxy to TLS (self-signed upstream verification disabled). |
| `REVERSE_PROXY_WS` | `yes` | RangeBox/noVNC and terminal WebSockets. |
| `REVERSE_PROXY_READ_TIMEOUT`, `REVERSE_PROXY_SEND_TIMEOUT` | `3600s` | Long-lived VNC sessions and SSE streams. |
| `REVERSE_PROXY_BUFFERING`, `REVERSE_PROXY_REQUEST_BUFFERING` | `no` | SSE and large uploads must stream. |
| `MAX_CLIENT_SIZE` | `520m` | Largest upload is the 512 MB database restore snapshot. |
| `ALLOWED_METHODS` | `GET\|POST\|PUT\|PATCH\|DELETE\|OPTIONS\|HEAD\|QUERY` | The platform REST API uses `PUT`, `PATCH`, `DELETE`, and `OPTIONS`; BunkerWeb's default would return `405`. |
| `SECURITY_MODE` | `detect` | Start without blocking learner payloads. |
| `MODSECURITY_SEC_RULE_ENGINE` | `DetectionOnly` | Log CRS hits for tuning before enforcement. |
| `USE_GZIP`, `USE_CLIENT_CACHE` | `no` | The frontend already owns compression and cache policy. |
| `USE_BAD_BEHAVIOR`, `USE_ANTIBOT`, `USE_LIMIT_REQ` | `no` | The platform already rate-limits sign-in and API routes; banning learners on 401/403/404 counts would disrupt exercises. |
| `USE_REAL_IP` | `no` (default) | Direct edge sees the real client. Enable only behind a trusted CDN/proxy and set `REAL_IP_FROM` and `REAL_IP_HEADER`. |
| `USE_BUNKERNET`, `SEND_ANONYMOUS_REPORT` | `no` | No unsolicited outbound threat-intel or telemetry from a training platform. |
| `USE_DNSBL` | `no` (default) | Private/lab traffic should not trigger external lookup latency. |
| `AUTO_LETS_ENCRYPT`, `GENERATE_SELF_SIGNED_SSL` | `no`, `yes` | Evaluation uses a generated certificate; promote with real certificates or keep TLS termination upstream. |
| `DISABLE_DEFAULT_SERVER` | `yes` | Reject unknown Host headers instead of serving the app for any name. |

`KEEP_UPSTREAM_HEADERS` keeps the platform's own CSP, CSP-Report-Only,
Permissions-Policy, and X-Frame-Options headers. BunkerWeb still adds its basic
security headers; verify the browser console and CSP after enabling.

## Tuning from detect to block

1. Exercise the real flows against the evaluation port: login, MFA, workbook
   upload/download, exercise test runs, RangeBox WebSocket, admin backup
   download/restore, API token refresh, wiki pages.
2. Inspect ModSecurity audit logs in the BunkerWeb container (or forward them to
   the monitoring stack). Group hits by rule ID and request path.
3. For each hit, decide: false positive, expected platform content, or real
   attack. Add narrow exclusions or rule updates only for the false positives.
   Never disable CRS globally or whitelist all POST bodies.
4. Change `.env` to `BUNKERWEB_SECURITY_MODE=block` and
   `BUNKERWEB_MODSEC_ENGINE=On`; recreate the scheduler and confirm `403`
   behaviour for a known-bad probe and normal behaviour for the platform flows.
5. Keep the platform's own controls as the primary defense. The WAF is defense
   in depth, not an authorization or tenant-isolation boundary.

Lab payloads are intentionally adversarial. A classroom deployment that runs
attack labs against the platform UI during a WAF evaluation should keep detect
mode or exclude the lab-session routes that carry uploaded answer text.

## Cutover and rollback

To make BunkerWeb the public edge:

1. Terminate public DNS/TLS at the chosen edge. Either provide certificates to
   BunkerWeb (`USE_CUSTOM_SSL=yes`, mount certificate files, and publish
   `443:8443/tcp`), or keep a TLS-terminating proxy in front and set the trusted
   real-IP settings.
2. Change the host port mappings in `deploy/bunkerweb/.env` to
   `BUNKERWEB_HTTP_PORT=80` and `BUNKERWEB_HTTPS_PORT=443`. If the platform
   frontend still binds `80`/`443`, restrict its ports to loopback or stop its
   host publication first; do not run two listeners on the same port.
3. Keep `8443` (workbook alternate origin) on the frontend or add a second
   BunkerWeb site; the default stack fronts the main HTTPS origin only.
4. Verify `/api/version`, `/login`, `/login/`, `/wiki/`, a RangeBox session, an
   upload, and the admin monitor checks through the public hostname.
5. Update monitoring/black-box checks to probe the new edge and confirm the
   platform's own header checks still pass.

Rollback: point DNS/ports back to `ocr-frontend` (or restore the previous port
bindings) and `docker compose -f deploy/bunkerweb/docker-compose.yml down`.
No platform database or application state is changed by the WAF stack.

## Security review checklist

- [ ] Images pinned by tag and `@sha256` digest.
- [ ] `BUNKERWEB_API_TOKEN` is a unique random value and stays in `.env` (mode
      `600`), never in Git.
- [ ] `OCR_NETWORK` is the platform bridge; no `network_mode: host`, no Docker
      socket, no privileged container, no host bind mount.
- [ ] Container runs read-only with `cap_drop: ALL`,
      `no-new-privileges:true`, memory/PID limits, and log rotation.
- [ ] Start in detect mode; promote only after documented false-positive tuning.
- [ ] No BunkerWeb UI/API port is published; the scheduler API stays on the
      private `ocr-bw-universe` network.
- [ ] No BunkerNet or anonymous reporting.
- [ ] Real certificates or trusted upstream TLS before production internet use.
- [ ] AGPL-3.0 source offer recorded if the image is modified.

## Tests

`platform/backend/tests/test_bunkerweb_edge.py` asserts the stack stays
digest-pinned, hardened, on private/internal networks with no host socket or
host network, uses the platform-compatible methods and streaming settings, and
keeps ModSecurity in detect mode by default. The file is validated by
`docker compose config` (see the test) so syntax drift is caught without
starting containers.
