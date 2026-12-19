# Release 5.65.71 deliverables

Date: 19 December 2026

Unifies fictional organisations across learner-facing content under the
**Trailline** name and refreshes release integrity evidence.

## Changes

- **One fictional organisation name.** Fictional employers, vendors, clients,
  and scenarios across workbooks, labs, templates, generated curriculum data,
  and test fixtures now use **Trailline**. Real products, tools, standards,
  external training providers, and person names were preserved.
- **Coordinated lab content.** Lab domains, email addresses, account names,
  database names, HTML copy, helper scripts, and solver checks were updated
  together. Stable lab slugs and workbook paths remain unchanged for progress
  and deep-link compatibility; the Meridian data-breach SQL dump, the Kestrel
  Ridge staging note, and the Kestrel architecture container folders were
  renamed after updating every reference.
- **Narrative and data hygiene.** Awkward double-entity prose from formerly
  separate organisations was corrected, the firewall template no longer
  refers to two employers, and generic sample customer names were normalised
  to Trailline. Deterministic malware sample hashes and the external-target
  mirror hash were refreshed to match the renamed generators and staging note.
- **Generated outputs refreshed.** Regenerated 224 lab test manifests,
  competency contracts, lab outcomes, NICE mappings where applicable,
  workbook coverage, curriculum docs, competency review packets, the OpenGRC
  training map, and the runtime software-integrity manifest.
- **Release metadata.** Bumped the platform, frontend, manual, and API version
  to `5.65.71`; added the `5.65.71` release-tag entry; regenerated and signed
  the 969-file / 224-lab supply-chain lock.

## Verification

- Backend: `989 passed, 666 skipped` locally; CI DB-backed suite green.
- Frontend: `277 passed` across 66 test files; ESLint 0 errors; accessibility
  lint baseline passed; i18n budget passed; bundle budget passed; production
  build succeeded in CI and deployment.
- Lab and documentation gates: 224 manifests and fake-lab metadata validated;
  `lab_qa.py --static` passed with 0 errors and 14 pre-existing warnings;
  `lint_labs.py --check` 0 errors; `validate-lab.py --all` 0 errors;
  `check-malware-governance.py` passed with refreshed hashes;
  `check-external-targets.py --offline` passed; content alignment,
  documentation map, link checks, publication audit, privacy/flag audits, and
  release coverage gates passed.
- Release preflight: versions agree at `5.65.71`, signed lock verified against
  the pinned release key, integrity manifest stable, all seven triggered CI
  gates green on `c976d978`.

## Deployment

Production and development verified at `/api/version` `5.65.71` and `/health`
healthy, Alembic `0081_webauthn` (no migration). Production rollback images
`pre-v5.65.71` are present. Development deployed with
`DEPLOY_TAG=v5.65.71 bash scripts/deploy-updates.sh --platform`; production
deployed with `bash scripts/deploy-inplace.sh --tag v5.65.71`. Both rebuilt
14 wiki sites.
