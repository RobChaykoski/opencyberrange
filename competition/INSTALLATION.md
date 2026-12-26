# Installation

The authoritative installation instructions are the README quick start and the
deployment manual:

- [README quick start](../README.md#quick-start)
- [Server deployment guide](../Manual-Lite/00_Server_Deployment/01_Prerequisites.md)
- [Local deployment](../Manual-Lite/00_Server_Deployment/02_Local_Deployment.md)
- [Upgrade and verify](../Manual-Lite/00_Server_Deployment/07_Upgrade_And_Verify.md)
- [Deployment runbook](../docs/DEPLOYMENT-RUNBOOK.md)

## Evaluation environment requirements

From the README, the Community / Academic single-host profile requires:

- Ubuntu 24.04 LTS (22.04 is supported for upgrades), root or `sudo` access
- Docker Engine 24+ with Compose v2
- Minimum planning figures: 4 CPU cores, 32 GB RAM, and 100 GB disk for an
  evaluation install; 8+ cores, 64 GB RAM, and 500 GB with prebuilt lab images
  are recommended. These are sizing guidance, not a benchmarked capacity claim.
- Ports 80/TCP, 443/TCP, and 51820/UDP (5555/TCP only for WSTunnel); keep
  8000/TCP and 5000/TCP closed.

For a fresh install, verify the signed tag and the supply-chain lock before
running the root installer, following the README quick start exactly. The
installer repeats the supply-chain check before writing the platform.

## Failed installation or upgrade

Follow [docs/DEPLOYMENT-RUNBOOK.md](../docs/DEPLOYMENT-RUNBOOK.md) and run:

```bash
bash scripts/post-install-check.sh
```

The checker reports missing tools, container state, database schema, health
endpoints, users, and backup capacity. Some host-level systemd unit installation
steps require interactive `sudo`.

## Reproducibility note

The competition documentation is on `main`; for the exact release baseline use
signed tag `v5.65.90` (commit `5ed8536a`) and follow the tag's own README and
runbook. Do not use production credentials or private deployment values in a
demonstration environment.
