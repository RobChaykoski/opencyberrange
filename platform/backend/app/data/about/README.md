# About inventory

This directory is copied into the backend image and served by the authenticated
`/api/about` endpoints.

- `about.json` — generated component, licence, branding, and SBOM inventory.
- `build.json` — generated build identity: release, git revision, build time, and
  pinned runtime versions.
- `licenses/` — copies of the project and third-party licence documents.
- `sbom/` — CycloneDX SBOMs and their checksum manifest.

Do not edit these files by hand. Regenerate them with:

```bash
python scripts/generate-about.py
```

The SBOM and CBOM JSON files are generated separately:

```bash
# Frontend (run from platform/frontend; the full lockfile includes build/test tooling)
npm sbom --sbom-format cyclonedx --package-lock-only \
  > ../backend/app/data/about/sbom/frontend.cdx.json

# Backend (use a clean environment built from platform/backend/requirements.txt)
pip install cyclonedx-bom
cyclonedx-py requirements platform/backend/requirements.txt \
  -o platform/backend/app/data/about/sbom/backend.cdx.json

# Ready-labs shared simulator image and cryptography inventory
python scripts/generate-lab-simulator-sbom.py
python scripts/generate-cbom.py
```

Then run `python scripts/generate-about.py` again to refresh `about.json` and
`sbom/manifest.json`. See [`docs/ABOUT-AREA.md`](../../../../../docs/ABOUT-AREA.md)
and [`docs/CBOM.md`](../../../../../docs/CBOM.md) for the page design, access
rules, and cryptographic inventory.
