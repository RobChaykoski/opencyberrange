# Release 6.0 rehearsal plan

Status: **prepared; execution waits on the 82 ready-lab SME contract reviews**.
This is the operator runbook for the final Release 6.0 clean-install,
migration, and restore-drill rehearsal. The authoritative scope remains
[`RELEASE-6-SCOPE.md`](RELEASE-6-SCOPE.md); the signed tag and `versions.yaml`
win over any checklist below.

## Entry gates (repo-side and human-side)

Run from the repository root on the release commit:

```bash
python scripts/audit-release6-coverage.py --require-reviewed
python scripts/export-contract-reviews.py --check
python scripts/validate-competency-contracts.py
python scripts/documentation_map.py --check
python scripts/check-links.py --mkdocs
python scripts/audit-publication.py --summary
python scripts/check-licences.py
python scripts/generate-cbom.py --check
python scripts/generate-lab-simulator-sbom.py --check
python scripts/release-preflight.py
```

`audit-release6-coverage.py --require-reviewed` currently fails only on the 82
`baseline_derived` contracts (230 of 312 reviewed); structural gaps are 0. Do
not edit the generated contracts or fabricate reviewer attestations. Reviews
are recorded through `/contract-review` or the reviewed export workflow in
[`COMPETENCY-REVIEW-GUIDE.md`](COMPETENCY-REVIEW-GUIDE.md).

## 1. Clean-install rehearsal (disposable Ubuntu 24.04 host)

1. Clone the repository, import `docs/release-signing-key.asc`, verify the
   candidate tag and `supply-chain.lock.json` using the commands in the
   [README quick start](../README.md#quick-start).
2. Run `sudo bash scripts/setup-range-server.sh --install` on the clean host.
3. Confirm `/api/version` matches the tag, `/health` reports database up,
   Alembic head is `0083_inline_schema_parity`, and the first-run wizard
   completes.
4. Run `bash scripts/post-install-check.sh` and record the summary.
5. Complete one learner journey: register/approve, launch a lab, submit a
   flag, write an evidence-notebook finding, download a certificate and
   profile transcript, and delete the account.
6. Run the live harness on a canary lab:
   `python scripts/lab_harness.py --lab linux-1-1-ssh-service-detection --runs 1 --no-build`.
7. Record the evidence in the release deliverable and deployment statement.

## 2. Upgrade/migration rehearsal (from the current deployed release)

1. Take a fresh backup on development and confirm the `pg_dump` and erasure
   ledger exist with mode `0600`.
2. Deploy the candidate tag to development with
   `DEPLOY_TAG=<tag> bash scripts/deploy-updates.sh --platform`.
3. Verify `/api/version`, `/health`, Alembic head, `post-install-check.sh`,
   and tenant isolation:
   `docker exec -i ocr-backend python - < scripts/check-tenant-isolation.py`
   (expect `PASSED`, 49 tenant tables, 0 leaked).
4. Confirm `docs/COUNTS.md` counts match the development `labs` table (the
   development host retains 9 extra draft test rows).
5. Repeat the same verification on production after the signed tag is ready.

## 3. Restore drill

Run on development, then production:

```bash
bash scripts/restore-drill.sh
```

Record the dump filename, object count, and table counts in
[`BACKUP-RESTORE-TEST.md`](BACKUP-RESTORE-TEST.md). The drill restores into a
scratch database and never modifies the live database. Confirm a deleted test
account does not reappear after restore (suppression ledger) and that the
`activity_events` append-only tolerance behaves as expected.

## 4. Release close-out

1. Run the full quality gates and confirm every triggered workflow is green on
   the release commit.
2. Refresh `versions.yaml`, `platform/backend/app/version.py`,
   `platform/frontend/package.json`, `Manual-Lite/VERSIONS.md`,
   `docs/status-hosts.json`, `docs/RELEASES.md`, `CHANGELOG.md`, the overview
   pack, `LICENSING.md`, About inventory, SBOM/CBOM, and the integrity manifest.
3. Run `python scripts/supply_chain.py --update`, re-sign the lock with the
   release key, verify with the pinned fingerprint, and create the signed tag.
4. Deploy the signed tag to development and production; record rollback image
   tags (`pre-<tag>`) and the deployment evidence in
   [`PRODUCTION-DEPLOYMENT-STATEMENT.md`](PRODUCTION-DEPLOYMENT-STATEMENT.md).
5. Confirm the `Publish release` and `Publish documentation` workflows succeed.

## Current evidence (28 December 2026)

- Code-side Release 6.0 items: evidence engine, rubric registry, analytics,
  coverage shape, learner-visible score gate, authentication hardening, and
  recovery-code-used notifications are implemented.
- Catalogue: 312 labs / 20 tracks / 301 workbook-mapped; every new lab has a
  workbook page, prerequisites, tools metadata, evidence requirement, manifest,
  quiz fallback, and competency contract.
- `audit-release6-coverage.py --fail-on-gaps`: 0 structural gaps;
  `--require-reviewed`: blocked by the 82 pending SME reviews.
- Restore drill and clean-install rehearsal remain to be executed against the
  final 6.0 candidate after the reviews clear.
