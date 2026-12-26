# Testing and validation

## Automated gates

The repository's workflows in `.github/workflows/` run CI, quality,
documentation, security, dependency, and release checks. For the `v5.65.90`
release commit (`5ed8536a`), all triggered gates passed: CI, Quality checks,
CodeQL, Trivy, image vulnerability scan, OpenSSF Scorecard, Security delta
review, Publish release, and Publish documentation.

Quality checks include, among others:

- signed supply-chain lock and integrity manifest verification;
- lab metadata schema validation and `validate-lab.py --all`;
- `lab_qa.py --static` (workbook images, links, flags, commands, tool versions,
  IPs) and `lint_labs.py --check`;
- content alignment, lab counts, topology, journey, accessibility/i18n
  baselines, and documentation map/link checks;
- lab isolation and flag-exposure audits.

## Local verification during this release

- **Backend suite:** 1,693 passed, 4 skipped against a temporary PostgreSQL 17
  container (the 4 skips are bash-script restore-drill tests on Windows; the
  restore drill was run directly on Development instead).
- **Frontend:** 309 tests passed; lint 0 errors (existing warnings baselined);
  build and bundle budget passed; i18n and accessibility lint baselines passed.
- **Development host:** fresh backup + immediate restore drill passed with
  matching counts across eight tracked tables; tenant-isolation probe passed;
  backend health, schema, users, compose, and frontend post-install checks
  passed.
- **Release preflight:** passed with all 7 triggered gates green.
- **Lab static proof:** `scripts/lab-release-proof.py` reports 230 labs, 0
  failures, 180 pass, 50 marked for review (`difficulty_evidence`).

## What was not run in this pass

- The live lab harness (`scripts/lab_harness.py --lab <slug> --runs 1`) was not
  run for every lab in this environment; it requires Docker and lab images.
- No independent penetration test, external accessibility audit, or controlled
  learning-outcomes study exists.
- Load/capacity figures are documented separately in
  [docs/LOAD-TEST-BASELINE.md](../docs/LOAD-TEST-BASELINE.md); they are not
  extrapolated here.

## Reproduce the core checks

```bash
# Backend (requires TEST_DATABASE_URL for DB-backed tests)
cd platform/backend && python -m pytest -q

# Frontend
cd platform/frontend && npm ci && npm test -- --run && npm run lint && npm run build

# Docs and lab gates
python scripts/release-preflight.py --skip-ci
python scripts/lab_qa.py --static
python scripts/validate-lab.py --all
python scripts/documentation_map.py --check
python scripts/check-links.py --mkdocs
```

See [docs/RELEASE-TEST-PLAN.md](../docs/RELEASE-TEST-PLAN.md) for the 20-test
release matrix, including manual evidence required before a public release.
