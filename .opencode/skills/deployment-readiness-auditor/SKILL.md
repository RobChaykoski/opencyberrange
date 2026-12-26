---
name: Deployment Readiness Auditor
description: "Use before a cohort release to review OpenCyberRange deployment configuration, dependencies, migrations, secrets handling, signed supply chain, image availability, health checks, backups, and rollback readiness. Produces a go/no-go report and never deploys to production without explicit approval."
---

# Deployment Readiness Auditor

Decide whether the repository and target host are ready for a cohort
deployment, and identify what would make rollback safe. This is a review and
verification skill; do not perform production changes without explicit operator
approval and the repository release procedure.

Emit findings in the shared schema at
`../cohort-test-orchestrator/references/findings-schema.md`.

## Read first

- `.opencode/bootstrap.md`, `versions.yaml`, current signed tag,
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`,
  `docs/DEPLOYMENT-RUNBOOK.md` / `docs/OPERATIONS.md` where present.
- `scripts/deploy-updates.sh`, `scripts/deploy-inplace.sh`,
  `scripts/release-preflight.py`, `scripts/post-install-check.sh`,
  `scripts/supply_chain.py`, `scripts/check-alembic-safety.py`,
  `scripts/check-dependency-currency.py`, `scripts/check-image-pins.py`,
  `scripts/check-nginx-security-headers.py`, `scripts/security-delta-review.py`.
- `docker-compose*.yml`, `.env.example` / configuration docs (never print real
  secrets), `platform/backend/alembic/` and migration head.
- CI workflows under `.github/workflows/`.

## Checks

### 1. Repository and release integrity

- Working tree clean; signed release tag matches `versions.yaml` and the
  intended commit; supply-chain lock signature verifies; integrity manifest
  matches labs.
- Docs/counts/contracts/lab manifests generated and current:
  `scripts/check-lab-counts.py --check`, `scripts/check-content-alignment.py`,
  `scripts/validate-competency-contracts.py`,
  `scripts/audit-release6-coverage.py --fail-on-gaps`.
- CI status for the target commit is green across triggered workflows.

### 2. Configuration and dependencies

- Secrets are supplied via environment/secrets, not committed; example config
  contains no real credentials. Check ignored files/gitrepo for accidental keys
  without printing values.
- Dependencies and container images are pinned and reviewed; Trivy/dependency
  scan results contain no unresolved critical/high issues; no unintended new
  packages or base images.
- Reverse proxy security headers, TLS certificates/expiry, CSP, and wiki cookie
  settings are valid (`scripts/check-nginx-security-headers.py`,
  `scripts/check-csp-hash.py`).

### 3. Database and migrations

- Alembic history is linear/safe (`scripts/check-alembic-safety.py`), expected
  head is deployed, and backup/restore path is known.
- Migration rollback or forward-fix plan documented; no destructive surprises.

### 4. Build, images, and host readiness

- Backend/frontend builds succeed; prebuilt lab images exist for the cohort's
  designated labs (especially where on-demand build is disabled).
- Host disk/memory/CPU headroom meets expected cohort capacity; Docker service
  and volumes healthy; no stale orphan containers/networks from prior tests.
- Wiki build succeeds and all configured sites publish.
- Monitoring/backup timers/units are installed with next-run evidence if
  applicable; note root/sudo actions not completed.

### 5. Deploy and rollback rehearsal (dev/staging only unless approved)

- Record current deployed image IDs/tags and rollback images/tags before any
  change.
- Run dry-run/preflight and health checks: `/api/version`,
  `scripts/post-install-check.sh`, database integrity/dimension checks.
- Verify rollback procedure (image tags/commit/backup) is documented and
  executable; do not claim a rollback drill passed unless performed.
- Record whether temporary dev tags were used and cleaned up; ensure production
  remains on its signed release when only dev was touched.

## Commands

```bash
python scripts/release-preflight.py
python scripts/supply_chain.py --check --signature supply-chain.lock.json.asc \
  --gpg-public-key docs/release-signing-key.asc \
  --gpg-fingerprint 68A817762C831475F00DB54E775050A4C4921814
python scripts/check-alembic-safety.py
python scripts/check-lab-counts.py --check
python scripts/check-nginx-security-headers.py
bash scripts/post-install-check.sh
```

Add `--database-url`/host-specific paths only from secure operator environment.
Do not paste secrets into logs.

## Acceptance gates

- Preflight passes, CI green, signed lock valid, migrations at expected head.
- Health checks pass on target host, all designated image assets present, no
  critical/high vulnerability, rollback path verified.
- Zero open P0 deployment blockers.

## Report format

1. Target environment, commit/tag/version, host health timestamp.
2. Gate table (config, secrets, migrations, lock, images, health, rollback)
   with PASS/FAIL/NOT VERIFIED and evidence.
3. Findings in shared schema.
4. Rollback summary and any operator actions still required.
5. Go/no-go recommendation with conditions.
