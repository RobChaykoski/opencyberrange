# BunkerWeb WAF edge (optional)

This directory contains an opt-in Compose stack that places
[BunkerWeb](https://github.com/bunkerity/bunkerweb) 1.6.20 in front of the
OpenCyberRange frontend for evaluation. It is not part of the platform Compose
project and is not required for a normal install.

Read [`docs/BUNKERWEB-WAF.md`](../../docs/BUNKERWEB-WAF.md) for architecture,
tuning, cutover, rollback, and licence notes before starting it.

```bash
cd deploy/bunkerweb
cp .env.example .env
# set SERVER_NAME and BUNKERWEB_API_TOKEN in .env
docker compose --env-file .env up -d
docker compose --env-file .env logs --tail=100 bunkerweb bw-scheduler
```

The default host ports are `18080` (HTTP) and `18443` (HTTPS), so the stack can
run beside the existing `ocr-frontend` on `80`/`443`. BunkerWeb joins the
platform bridge network as `ocr-edge` and proxies to `frontend:443`.

The image tags are pinned to `@sha256` digests and the stack keeps the
upstream hardened container pattern (`read_only`, `cap_drop: ALL`,
`no-new-privileges`, fixed internal scheduler network, no host networking).
BunkerWeb is AGPL-3.0; the platform pulls the unmodified image at runtime and
does not link it into the application. See `docs/BUNKERWEB-WAF.md` for the
licence and redistribution position.
