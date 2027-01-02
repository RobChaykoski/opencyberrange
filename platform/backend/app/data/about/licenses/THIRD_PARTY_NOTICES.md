# Third-Party Notices

This file is the third-party attribution inventory for OpenCyberRange. It is
**not legal advice**. Confirm the exact licence for the versions you distribute
and include the full licence text and copyright notice for each component.

This updated build is based on the upstream OpenCyberRange/OCR-Lite build by
Lewis Heuermann. Keep the upstream `LICENSE`, `NOTICE`, and
[`BUILD_NOTICE.md`](BUILD_NOTICE.md) with any distribution.

## Attribution checklist

Before publishing a source archive, container image, or hosted deployment:

1. Keep the project `LICENSE`, `NOTICE`, `LICENSING.md`, and `BUILD_NOTICE.md`.
2. Keep the licence text for every third-party component you distribute.
3. Preserve copyright lines and any `NOTICE` files required by Apache-2.0
   components.
4. Include the licence text for MPL-2.0 and LGPL components listed below.
5. Audit the packages installed inside each lab container, not only the
   backend and frontend.
6. Generate an SBOM for each release and store it with the build artifacts.

Possible SBOM and CBOM commands:

```bash
cd platform/backend
pip-audit -r requirements.txt
# or generate a CycloneDX SBOM with your preferred tool

cd ../frontend
npm sbom --sbom-format=cyclonedx > ../../sbom-frontend.cdx.json

# Repository-maintained About/CBOM artefacts
python scripts/generate-cbom.py --check
python scripts/generate-lab-simulator-sbom.py --check
```

## Project licence

The project source and its original content are licensed under the
**PolyForm Noncommercial License 1.0.0**. See [`LICENSE`](LICENSE),
[`NOTICE`](NOTICE), [`LICENSING.md`](LICENSING.md), and
[`BUILD_NOTICE.md`](BUILD_NOTICE.md). Third-party components remain under
their own licences; the project licence does not override them.

## January 2027 external resource evaluation

The January 2027 evaluation (`docs/INTEGRATION-EVALUATION-2027-01.md`) records
these references and the licence handling used:

- **BunkerWeb** (`bunkerity/bunkerweb` 1.6.20, AGPL-3.0,
  <https://github.com/bunkerity/bunkerweb>) is pulled as an unmodified,
  digest-pinned container by the optional `deploy/bunkerweb/` stack. No source
  or documentation is redistributed in this repository. If the image is
  modified and offered as a network service, the AGPL-3.0 corresponding-source
  obligation applies.
- **OWASP ASVS 4.0.3** (CC BY-SA 4.0) is the source of the derived chapter map
  in `docs/OWASP-ASVS-4.0-LAB-MAP.md` and
  `platform/backend/app/data/asvs-4.0-lab-map.yaml`. Notice:
  `THIRD_PARTY_LICENSES/OWASP-ASVS-4.0-CC-BY-SA-4.0-NOTICE.txt`.
- **AD-Attack-Defense** (`infosecn1nja/AD-Attack-Defense`) declares no licence;
  it is link-only and no content is copied.
- **toniblyx/my-arsenal-of-aws-security-tools** (Apache-2.0) and
  **wtsxDev/reverse-engineering** (no licence declared) are reference-only;
  no content is copied.
- **jivoi/awesome-osint** (CC-BY-SA-4.0) is link-only in the OSINT register;
  derived lists would keep the share-alike notice.
- **analysis-tools-dev/static-analysis** (MIT), **awesome-pcaptools**,
  **awesome-web-security**, **awesome-cyber-skills**, **awesome-devsecops**
  (CC0-1.0), **j00ru/ctf-tasks** (Apache-2.0), and the OWASP Testing Project
  archive are link-only reading references in
  `docs/LEARNING-RESOURCES.md`; no third-party text is vendored.
- **How to start RE/malware analysis?** (`hshrzd.wordpress.com`) has no explicit
  permissive licence and is link-only.

## Optional SOC copilot service

`services/soc-copilot/` adapts the advisory-only alert triage helper from
[`philfunk/cyber-range`](https://github.com/philfunk/cyber-range) (MIT,
Copyright (c) 2026 Philippe Funk). It uses Python's standard library, includes a
deterministic fallback, and has no automated-response endpoint. Upstream
licence text: `services/soc-copilot/LICENSE.upstream`. Generated reports are
bounded and advisory only; optional Ollama analysis is disabled unless
`OLLAMA_URL` is configured.

## Release 4 update

- Backend adds `ldap3==2.9.1` (LGPL-3.0-only), `python3-saml==1.16.0` (MIT),
  `lxml` (BSD-3-Clause), and `xmlsec` (MIT) for enterprise directory and SAML
  sign-in. Licence texts are in `THIRD_PARTY_LICENSES/LGPL-3.0.txt`,
  `MIT.txt`, and `BSD-3-Clause.txt`.
- The optional SSO test stack adds Dex (`ghcr.io/dexidp/dex:v2.42.0`,
  Apache-2.0) and osixia/openldap 1.5.0 (MIT image, OpenLDAP Public License 2.8
  server). The OpenLDAP text is `THIRD_PARTY_LICENSES/OpenLDAP-2.8.txt`.
- The topology node image (`ocr-lab/topology-node:latest`) is built locally from
  `platform/topology-node`. It contains Alpine packages, OpenSSH (BSD), iproute2
  (GPL-2.0), nftables (GPL-2.0), and Python (PSF). The licence texts already in
  this directory cover GPL-2.0 and BSD-3-Clause. A CycloneDX SBOM is committed at
  `platform/backend/app/data/about/sbom/topology-node.cdx.json`; the image build
  context is covered by `supply-chain.lock.json`.
- Workbook PDF export vendors `html2pdf.js` 0.10.2 at
  `Workbook/javascripts/html2pdf.bundle.min.js` (MIT, Copyright Erik Koopmans).
  The licence text is `Workbook/javascripts/html2pdf.LICENSE.txt`; the source is
  pinned from the 0.10.2 release and its SHA256 is recorded in the workbook
  vendor note.
- Workbook diagrams vendor `mermaid` 11.17.2 at
  `Workbook/javascripts/mermaid.min.js` (MIT, Copyright Knut Sveidqvist). The
  licence text is `Workbook/javascripts/mermaid.LICENSE.txt`. Serving it
  locally keeps the wiki CSP free of third-party script origins; the SHA256 is
  recorded in the workbook vendor note.
- Both SSO images are profile-gated (`--profile sso`). They are pulled, not
  redistributed, and are not started on a normal install.
- Release 4 changes are recorded in `CHANGELOG.md`, `versions.yaml`, and the
  About inventory (`platform/backend/app/data/about/about.json`).

## Arkime lab stack

The `network-2-7-arkime-session-triage` lab adds two Apache-2.0 components:

- **Arkime 6.9.2** (Apache-2.0, <https://github.com/arkime/arkime>) is
  downloaded as the pinned Debian 13 package during the lab image build. The
  exact SHA-256 is in the lab Dockerfile; the package is not committed to this
  repository. The licence text is `THIRD_PARTY_LICENSES/Apache-2.0.txt`.
- **OpenSearch 2.19.3** (Apache-2.0, <https://opensearch.org/>) is pulled from
  the official image by digest and is not redistributed by this repository. The
  same licence text applies.
- The synthetic capture is generated by the lab's `seed_pcap.py`. No
  third-party packet capture or dataset is bundled.
- **Scapy** (GPL-2.0-only, <https://scapy.net/>) is installed as the Debian
  `python3-scapy` package for the lab's synthetic capture generator. The
  generator carries the GPL-2.0 SPDX header; the licence text is
  `THIRD_PARTY_LICENSES/GPL-2.0.txt`.

## Ready-labs simulator and common lab tools (December 2026)

The 82 ready-lab exercises added in December 2026 share one simulator image,
built from `platform/labs/_shared/simulator/Dockerfile`:

- **Base image:** `python:3.11-slim@sha256:61e01f72680f86a5279ad510818ab7b2ee9f049822589d4e34e33e044360356c`
  (Python Software Foundation Licence 2.0 plus Debian package licences).
  The simulator installs no third-party Python packages and uses only the
  Python standard library. Its CycloneDX SBOM is
  `platform/backend/app/data/about/sbom/ready-labs-simulator.cdx.json`.
- **Lab tools:** the new labs declare `curl` and `python3` in every lab, with
  `jq` and `dig` (BIND 9) on selected exercises. These tools run in the
  learner desktop image; their licence families are:
  - **curl** — curl licence, `THIRD_PARTY_LICENSES/curl.txt`
  - **Python 3** — PSF Licence 2.0, `THIRD_PARTY_LICENSES/PSF-2.0.txt`
  - **jq** — MIT, `THIRD_PARTY_LICENSES/jq-MIT.txt`
  - **BIND 9 `dig`** — MPL-2.0, `THIRD_PARTY_LICENSES/BIND-MPL-2.0.txt`
- **Cryptography inventory:** the cryptographic algorithms, protocols, keys,
  and libraries used by the platform are recorded in
  `docs/CBOM.md` and `platform/backend/app/data/about/sbom/cbom.json`.
- All ready-lab fixtures are synthetic and offline; each lab has a workbook
  page, tester manifest, competency contract, prerequisites, and tool list.

## Threat map geography

The threat-map component renders a world outline and country centroids generated
from **Natural Earth 110m** data. Natural Earth is public domain; see
<https://www.naturalearthdata.com/about/terms-of-use/>. The generated file is
`platform/frontend/src/data/worldMap.js`. It contains no third-party runtime
code and is loaded only with the threat-map route.

## OWASP ZAP scan planner

The ZAP scan planner at `platform/frontend/public/tools/zap-scan/` is first-party
static HTML, CSS, and JavaScript. It links to the official ZAP download and
documentation pages and does **not** bundle, download, or redistribute ZAP. If a
future lab image installs OWASP ZAP (Apache-2.0), add the licence text, image
pin, and SBOM entry to the release record.

## ZAP lab target

The `web-11-11-zap-baseline-triage` target is a locally built Flask application.
It uses Python 3.12 (PSF) and Flask 3.0.3 / Werkzeug 3.0.6 (BSD-3-Clause). The
image is not redistributed, contains only synthetic community-arts content, and
makes no outbound calls. The ZAP scan itself is run by the learner from the
planner or a local install; it is not bundled with the platform.

## Open lab datasets and reference sources

The platform registers external lab-building sources in
`platform/backend/app/data/external-datasets.yaml`. The registry records the
licence, attribution, access, redistribution, commit pin, file size, and
SHA-256 for every fetchable entry. Raw third-party datasets are not committed
to this repository.

- **Security Datasets** (MIT, <https://securitydatasets.com/introduction.html>).
  Open-source attack telemetry from Roberto
  Rodriguez (@Cyb3rWard0g), Jose Luis Rodriguez (@Cyb3rPandaH), and the Open
  Threat Research community. The notice is
  `THIRD_PARTY_LICENSES/Security-Datasets-MIT.txt`. Keep the MIT text with any
  copied dataset. Some entries contain simulated credential material; review
  and redact before learner use.
- **Canadian Institute for Cybersecurity datasets** (CIC dataset terms,
  <https://www.unb.ca/cic/datasets/index.html>). Datasets from the University
  of New Brunswick may be redistributed,
  republished, or mirrored when the named dataset and its research paper are
  cited. The required citations are in
  `THIRD_PARTY_LICENSES/UNB-CIC-CITATION.txt`. The dataset page remains the
  authority for current terms.
- **Splunk attack_data** (Apache-2.0,
  <https://github.com/splunk/attack_data>). A curated attack-telemetry repository
  from Splunk and contributors. It uses Git LFS; fetch the media object, verify
  the registry SHA-256, and keep the Apache-2.0 licence and any NOTICE
  requirements.
- **OWASP Juice Shop** (MIT, <https://juice-shop.github.io/>). An
  intentionally insecure web application by Bjoern Kimminich and the OWASP
  Juice Shop contributors. It is used as a pinned lab application
  (`bkimminich/juice-shop:v20.4.0@sha256:9bba…`) on an isolated network with
  no egress. The notice is `THIRD_PARTY_LICENSES/Juice-Shop-MIT.txt`. Juice
  Shop is not affiliated with or endorsed by OpenCyberRange.
- **OWASP API Security Top 10 2023** (CC BY-SA 4.0,
  <https://api-security.owasp.org/editions/2023/en/0x00-header/>). The API
  security validation baseline from the OWASP API Security Project team. The
  notice is `THIRD_PARTY_LICENSES/OWASP-API-Top10-2023-CC-BY-SA-4.0-NOTICE.txt`.
  Keep the attribution and share-alike terms with any copied category text.
- **OWASP Top 10 2025** (CC BY 3.0, <https://top10.owasp.org/2025/>). The
  application-security validation baseline from the OWASP Top 10 Team. The
  notice is `THIRD_PARTY_LICENSES/OWASP-Top10-2025-CC-BY-3.0-NOTICE.txt`.
- **OWASP Agentic Skills Top 10** (CC BY-SA 4.0,
  <https://owasp.github.io/www-project-agentic-skills-top-10/>). The AI skill
  security baseline from the OWASP Agentic Skills Top 10 project team. The
  notice is
  `THIRD_PARTY_LICENSES/OWASP-Agentic-Skills-Top10-CC-BY-SA-4.0-NOTICE.txt`.
  Keep the attribution and share-alike terms with any copied category text.
- **OWASP Cheat Sheet Series** (CC BY-SA 4.0,
  <https://cheatsheetseries.owasp.org/>). The Docker Security and FastAPI
  Security cheat sheets are review references for container isolation and API
  controls. The notice is
  `THIRD_PARTY_LICENSES/OWASP-Cheat-Sheets-CC-BY-SA-4.0-NOTICE.txt`. Keep the
  attribution and share-alike terms with any copied text.
- **Threat Modeling Manifesto** (CC BY 4.0,
  <https://www.threatmodelingmanifesto.org/>). A design-review reference by the
  Threat Modeling Manifesto working group. The notice is
  `THIRD_PARTY_LICENSES/Threat-Modeling-Manifesto-CC-BY-4.0-NOTICE.txt`.
- **OpenCRE** (CC0-1.0, <https://www.opencre.org/explorer>). The Open Common
  Requirement Enumeration index from the OWASP OpenCRE project. The notice is
  `THIRD_PARTY_LICENSES/OpenCRE-CC0-1.0-NOTICE.txt`. CC0 does not require
  attribution; the project is credited here.
- **theZoo** (GPL-3.0-or-later for tooling; malware samples expressly
  excluded, <https://github.com/ytisf/theZoo>). A live-malware reference
  collection by Yuval Nativ, Lahad Ludar,
  5fingers, and contributors. The platform records family-level references
  only. It never copies, downloads, executes, or serves a theZoo sample. See
  `THIRD_PARTY_LICENSES/theZoo-GPL-3.0-NOTICE.txt` and
  `THIRD_PARTY_LICENSES/GPL-3.0.txt`.
- **vx-underground malware repository** (no licence declared; live malware,
  <https://vx-underground.org/>). A malware and source-code archive. It is
  reference-only and is never
  downloaded, mirrored, or served by the platform. See
  `THIRD_PARTY_LICENSES/vx-underground-NOTICE.txt`.
- **PCAP-ATTACK** (no licence declared,
  <https://github.com/sbousseaden/PCAP-ATTACK>). A public PCAP collection by
  Samir Bousseaden and contributors. It is reference-only until the author grants a
  redistribution licence. See `THIRD_PARTY_LICENSES/PCAP-ATTACK-NOTICE.txt`.
- **Aman Hardikar Forensics Practice Lab mind map** (free to use and share;
  attribution requested,
  <https://www.amanhardikar.com/mindmaps/ForensicChallenges.html>). A DFIR
  challenge and sample-image index by Aman Hardikar. It is a reading reference,
  not a dataset licence for its linked
  resources. See `THIRD_PARTY_LICENSES/Aman-Hardikar-NOTICE.txt`.
- **ArchiveBox** (MIT, <https://archivebox.io/>). A self-hosted web-archive and
  evidence-capture tool by Nick Sweeting and contributors. It is a reference
  tool for OSINT and web-evidence labs and is not vendored. If an institution
  runs it, keep the MIT notice with the copy.
- **OSINT Case** (GPL-3.0, <https://osintcase.com/>). A local investigation
  workspace for subjects, links, timelines, evidence, and reports, published by
  emrekybs. It is reference-only by default and the learner installs it
  locally. If it is baked into a shared lab image, keep it unmodified, include
  `THIRD_PARTY_LICENSES/GPL-3.0.txt`, and offer the corresponding source.
- **Gephi** (GPL-3.0, <https://gephi.org/>). A network-visualisation and
  graph-analysis application from Gephi contributors and the Gephi Consortium.
  It is reference-only by default. The same GPL-3.0 source-offer rule applies
  if it is baked into a shared image.
- **Cytoscape** (LGPL-2.1 desktop, MIT for Cytoscape.js, <https://cytoscape.org/>).
  A network analysis and visualization platform from the Cytoscape Consortium.
  It is reference-only by default. The desktop app is LGPL-2.1, so keep it
  unmodified with its notice and source access if bundled; Cytoscape.js is
  MIT-licensed and is the preferred option for an in-app graph.

The handling rules are in `docs/SECURITY-DATASETS.md`. Malware-source rules are
in `docs/MALWARE-SAMPLE-SOURCES.md`. Run
`python scripts/check-external-datasets.py` after changing the registry.

## Threat-awareness feeds

The optional Threat Awareness panel reads an aggregated snapshot produced by
`scripts/fetch-threat-feed.py`. The snapshot contains country-level counts only;
no individual address, hostname, or attack path is stored or shown.

- **FireHOL iplists** (<https://iplists.firehol.org/>). FireHOL publishes netset
  feeds that aggregate many upstream blocklists. FireHOL's own tooling is
  GPL-2.0; the feeds combine third-party sources, each with its own terms. The
  platform does not redistribute the feeds or individual entries. Confirm the
  current terms for every feed you enable and record the result in the
  deployment change log before scheduling a refresh.
- **DShield / SANS ISC** (<https://www.dshield.org/>). The top-attacking subnet
  list is used as an aggregate input through the FireWALL-E normalised netset.
  Attribute DShield/SANS ISC and confirm their current terms.
- **Blocklist.de** (<https://www.blocklist.de/>). Fail2ban attack reports are
  used as an aggregate input. Attribute Blocklist.de and confirm their current
  terms.
- **abuse.ch Feodo Tracker** (<https://feodotracker.abuse.ch/>). The aggressive
  botnet C2 blocklist is used as an aggregate input. Attribute abuse.ch and
  confirm their current terms.
- **OffSeq Mirage** (<https://feeds.offseq.com/>). The daily `ipv4-7d.txt`
  honeypot list is **CC BY 4.0** and TLP:CLEAR. Attribution: "OffSeq Mirage"
  with a link to <https://feeds.offseq.com/>. The platform aggregates country
  counts and does not retain individual addresses.
- **IPsum** (<https://github.com/stamparm/ipsum>). The level-3 list is
  **The Unlicense** (public domain). The platform aggregates country counts and
  does not retain individual addresses.
- **FireWALL-E / threat-intelligence-feeds**
  (<https://github.com/kraloveckey/ipsets-blocklist> and
  <https://github.com/kraloveckey/threat-intelligence-feeds>). The catalog
  metadata and the normalised DShield netset are **MIT**; every upstream feed
  keeps its own terms. The catalog is used to review candidate sources, not as
  a data feed.
- **`Cybersight-Security/Global-Threat-Map`** (GPL-3.0) is **not** used. See
  [ADR 0008](docs/decisions/0008-threat-awareness.md): its licence cannot be
  combined with the PolyForm Noncommercial platform licence, and it renders
  individual addresses with simulated attack paths. A plain outbound link is
  the only permitted use.
- **DB-IP Lite** (<https://db-ip.com/>). The IP-to-country Lite database is
  **CC BY 4.0** and is downloaded monthly on an operations host. The database
  file is not committed; only aggregated country counts are. Attribution:
  "IP geolocation by DB-IP (https://db-ip.com), CC BY 4.0." The WP
  Statistics `DbIP-City-lite` repository is a mirror of the same CC BY 4.0
  data. GeoForge is not used; see the threat-awareness operations page for the
  licence assessment.
- **RansomLook** (<https://www.ransomlook.io/>). Site content and API responses
  are **CC BY 4.0**; the tracker code is **AGPL-3.0** and is not used. The
  platform reads only `/api/stats` and `/api/hot` and stores aggregate totals
  and per-group post counts. Victim names, post links, cryptocurrency
  addresses, and peer addresses are excluded. Attribution: "Aggregated counts
  derived from RansomLook (ransomlook.io), CC BY 4.0." See
  [ADR 0009](docs/decisions/0009-intelligence-sources.md).
- **Violations Watch** (<https://violationswatch.org/>) is **not** used. It is
  human-rights OSINT containing unverified allegations against named actors and
  incidents involving children. It is out of scope for a cyber range and is
  rejected in ADR 0009 for legal, safeguarding, and political-risk reasons.

## 2.7.0 update

- No new third-party runtime dependencies are shipped in 2.7.0. Level quizzes
  reuse the existing backend stack.
- `scripts/check-licences.py` reports **OK** for the 2.7.0 tree.
- Valkey (`valkey/valkey:9.1.3-alpine`, BSD-3-Clause) replaces Redis 7.2 as the
  rate-limit store. The client is RESP-compatible, so the `redis://` URI and
  `redis-py` dependency are unchanged.
- Release signing uses GnuPG; it is not redistributed with the platform.

## 2.6.0 update

- No new third-party runtime dependencies are shipped in 2.6.0. Event
  certificates reuse the existing `fpdf2`, Pillow, and `qrcode` packages.
- `scripts/check-licences.py` reports **OK** for the 2.6.0 tree.
- CyberChef ships as a pinned static build in the frontend image
  (`/tools/cyberchef/`, Apache-2.0) so the student Tools panel works without
  internet access. Its notice and licence text are included here.
- Valkey is not bundled in 2.6.0. It is under evaluation as a BSD-3-Clause
  replacement for the Redis 7.2 rate-limit store; if adopted, its notice and pin
  will be added here and to the supply-chain lock.
- `scripts/GDG-Deploy.sh` uses the operator's Google Cloud CLI; the CLI is not
  redistributed with OpenCyberRange.
- GitHub Actions workflows use third-party actions; their licence terms remain
  with the action authors.
- Release signing uses GnuPG; it is not redistributed with the platform.
- The active release key fingerprint is
  `68A8 1776 2C83 1475 F00D B54E 7750 50A4 C492 1814`. The previous key
  (`8E81 B5F3 FDC5 F5A6 2B0C 2587 91FD 6FBC 4ADA FDA2`) is retained only for
  verifying older tags up to `v5.13.1`.

## Brand assets

The **SWOCTS** name and logo/crest are owned by **SWOCTS** and were created and
designed by **Avery Chaykoski**. They are brand assets, not software, and are
not licensed under the PolyForm Noncommercial License 1.0.0. See
[`BRANDING.md`](BRANDING.md). The OpenCyberRange name and shield are upstream
marks; keep their attribution.

## Backend runtime dependencies

These are the direct production dependencies from
`platform/backend/requirements.txt`. Transitive dependencies add more MIT, BSD,
Apache-2.0, ISC, PSF, and MPL-2.0 components; an SBOM is the reliable inventory.

| Package | Licence family | Notes |
|---------|----------------|-------|
| fastapi | MIT | Include copyright notice |
| uvicorn | BSD-3-Clause | Include copyright notice |
| sqlalchemy | MIT | Include copyright notice |
| psycopg (v3) | LGPL-3.0-only | Notice-sensitive; include licence and source/relink information |
| PyJWT | MIT | Include copyright notice |
| pwdlib | MIT | Include copyright notice |
| argon2-cffi | MIT | Include copyright notice |
| bcrypt | Apache-2.0 | Include licence and any NOTICE |
| python-multipart | Apache-2.0 | Include licence |
| pydantic | MIT | Include copyright notice |
| pydantic-settings | MIT | Include copyright notice |
| email-validator | Unlicense / CC0-1.0 | Public-domain dedication |
| python-dateutil | BSD-3-Clause | Include copyright notice |
| webauthn | BSD-3-Clause | Passkey/WebAuthn verification |
| PyYAML | MIT | Include copyright notice |
| docker (Python SDK) | Apache-2.0 | Include licence and any NOTICE |
| APScheduler | MIT | Include copyright notice |
| cryptography | Apache-2.0 OR BSD-3-Clause | Include the chosen licence text |
| requests | Apache-2.0 | Include licence |
| slowapi | MIT | Include copyright notice |
| fpdf2 | LGPL-3.0-only | Notice-sensitive; include licence and relinking/source information |
| matplotlib | PSF-based | Include licence |
| aiohttp | Apache-2.0 | Include licence |
| websocket-client | Apache-2.0 | Include licence |
| pywinrm | MIT | Include copyright notice |
| alembic | MIT | Include copyright notice |
| pyotp | MIT | Include copyright notice |
| redis (Python client) | MIT | Include copyright notice |
| qrcode | BSD | Include copyright notice |
| Pillow | HPND | Include copyright and licence notice |
| ldap3 | LGPL-3.0-only | Include `LGPL-3.0.txt` and relinking/source information |
| python3-saml | MIT | Include copyright notice |
| lxml | BSD-3-Clause | Include copyright notice |
| xmlsec (python-xmlsec) | MIT | Include copyright notice |

Notable transitive components include `certifi` (MPL-2.0), `pathspec`
(MPL-2.0), `pywin32` (PSF), `numpy` (BSD), `starlette` (BSD), `uvloop` (MIT),
`httptools` (MIT), `watchfiles` (MIT), `websockets` (BSD), `python-dotenv`
(BSD), and `mergedeep` (MIT, metadata may report the licence as unknown).

**Do not add PyMuPDF (`fitz`/`pymupdf`) to the runtime.** It is dual-licensed
AGPL-3.0 or Artifex Commercial and is not part of the shipped requirements.

## Frontend runtime dependencies

From `platform/frontend/package.json`. The generated `dist/` bundles these into
the frontend image.

| Package | Licence family | Notes |
|---------|----------------|-------|
| vue | MIT | Include copyright notice |
| vue-router | MIT | Include copyright notice |
| axios | MIT | Include copyright notice |
| echarts | Apache-2.0 | Instructor and Career GPS charts |
| @simplewebauthn/browser | MIT | Passkey/WebAuthn browser client |
| marked | MIT | Include copyright notice |
| dompurify | MPL-2.0 OR Apache-2.0 | This build uses the Apache-2.0 option |
| sortablejs | MIT | Include copyright notice |
| @novnc/novnc | MPL-2.0 | Include licence; disclose modifications to MPL files |
| KasmVNC web client 1.5.2 | GPL-2.0 | Vendored unmodified under `platform/frontend/public/kasm/`; source and hash in `docs/KASMVNC.md` |

`vue-eslint-parser` is a development/lint tool; it is not part of the runtime
bundle. Development-only packages (Vite, ESLint, plugins, `lightningcss`) are
not part of the shipped runtime, but their licences should still be retained if
you distribute the build toolchain or source archive. `lightningcss` is
MPL-2.0.

## Documentation and workbook tooling

The workbook is built with MkDocs and shipped as static HTML into the
`wiki_data` volume.

| Component | Licence family | Notes |
|-----------|----------------|-------|
| MkDocs | BSD | Include copyright notice |
| MkDocs Material | MIT | Include copyright notice |
| PyMdown Extensions | MIT | Include copyright notice |
| mkdocs-material-extensions | MIT | Include copyright notice |
| mergedeep | MIT | Transitive MkDocs dependency |
| Lunr | MIT | Bundled in the search index assets |
| Mermaid | MIT | If diagrams are rendered with Mermaid |
| html2pdf.js | MIT | If workbook PDF export is enabled |
| Pygments | BSD-2-Clause | Syntax highlighting |

MkDocs Material also bundles icon sets. If a built wiki includes them, retain
the notices for Material Design Icons (Apache-2.0), Font Awesome Free (icons
CC BY 4.0, fonts OFL-1.1, code MIT), Octicons (MIT), and Simple Icons (CC0-1.0).

## Fonts and icons

The MkDocs configurations request **Inter** and **JetBrains Mono**. If the
build bundles the font files, include the **SIL Open Font License 1.1** text and
the font copyright notices. Do not sell the fonts on their own. The frontend
CSS only names the fonts; it does not bundle them.

The inline SVG icons in `platform/frontend/src/components/icons/` include paths
adapted from:

- **Lucide** — ISC Licence.
- **Feather** — MIT Licence.

Other icons are original project artwork. See `THIRD_PARTY_LICENSES/` for the
licence texts.

## Container base images

Container images include their own licences and package notices. The current
image set is:

| Image | Licence family | Notes |
|-------|----------------|-------|
| `python:3.13-slim` | PSF plus Debian packages | Backend runtime |
| `python:3.11-slim` | PSF plus Debian packages | Ready-labs simulator and legacy lab targets |
| `python:3.12-slim` | PSF plus Debian packages | Wiki builder |
| `node:22-alpine` | Node.js MIT plus Alpine packages | Frontend build stage |
| `nginx:alpine` | BSD-2-Clause plus Alpine packages | Frontend runtime |
| `nginxinc/nginx-unprivileged:alpine` | BSD-2-Clause plus Alpine packages | VoIP evidence lab |
| `postgres:17-alpine` | PostgreSQL Licence plus Alpine packages | Platform database |
| `postgres:15-alpine` | PostgreSQL Licence plus Alpine packages | Legacy development database container |
| `valkey/valkey:9.1.3-alpine` | BSD-3-Clause plus Alpine packages | Rate-limit counters |
| `mysql:8.0` | GPL-2.0 | Web-lab database server |
| `php:8.1-apache` | PHP Licence 3.01 plus Apache-2.0 | Web-lab web server |
| `python:3.12-alpine` | PSF plus Alpine packages | Network lab target |
| `alpine:3.18` / `alpine:3.19` | Alpine package licences | Lab sidecars and builders |
| `ubuntu:22.04` / `ubuntu:24.04` | Ubuntu/Debian package licences | Desktop and lab targets |
| `kalilinux/kali-rolling` | Kali/Debian package licences | RangeBox and one lab target |
| KasmVNC 1.5.2 | GPL-2.0 | RangeBox desktop transport and vendored browser client; pinned package and source in `docs/KASMVNC.md` |
| `remnux/remnux-distro:noble` | REMnux/Debian package licences | RemnuxBox |
| `0x4d4c/inetsim@sha256:01fdf65489db7b9a77a33cc336ba1d5ddf23aded35eeb23f2c6455290ca595e8` | INetSim GPL-2.0 plus Debian packages | Third-party image; pinned to the reviewed digest |
| `openwrt/rootfs@sha256:46c12e45e9071aa5afb23ee0a1cda75e6a34f49eb0cf4f6fd171c6be2ce0162f` | OpenWrt GPL-2.0 plus OpenWrt package licences | Network-appliance lab; pinned to the reviewed 24.10.5 digest; corresponding source at <https://github.com/openwrt/openwrt> |
| `axllent/mailpit` | MIT | Development mail catcher only |

**Valkey is BSD-3-Clause.** It is the Linux Foundation fork of Redis 7.2 and is
RESP-compatible with the `redis-py` client. The bundled service stores only
ephemeral rate-limit counters.

If you distribute built images, include the licences for the installed packages
or provide a clear source/notice path. Do not assume the base image's licence
covers every package inside it.

KasmVNC is GPL-2.0. The RangeBox image installs the unmodified upstream Debian
package, and the platform serves an unmodified copy of its web client as a
separate program under `/kasm/`. The corresponding source is published at
<https://github.com/kasmtech/KasmVNC/tree/v1.5.2>; the exact package and SHA-256
are recorded in `docs/KASMVNC.md`.

## Lab toolchains

Each lab may install its own packages. The main notice-sensitive toolchains are:

| Component | Licence family | Where |
|-----------|----------------|-------|
| Apache HTTP Server | Apache-2.0 | Web lab containers |
| PHP | PHP Licence 3.01 (BSD-3-Clause-like) | Web lab containers |
| MySQL Server | GPL-2.0 | Web lab database containers |
| PyMySQL | MIT | Web lab application connector |
| Flask | BSD-3-Clause | Web lab applications |
| pymodbus | BSD-3-Clause | OT Modbus lab |
| paramiko | LGPL-2.1 | SSH lab target |
| Scapy | GPL-2.0-only | Build-time PCAP generator scripts (see below) |
| Volatility 3 | Volatility Software License 1.0 (VSL-1.0) | Memory/forensics labs and RangeBox |
| PyCryptodome | Public domain / BSD-2-Clause | Memory lab |
| INetSim | GPL-2.0 | Malware labs |
| KasmVNC | GPL-2.0 | RangeBox desktop server (Kali image) |
| Nmap | GPL-2.0 / Nmap Public Source Licence terms | RangeBox and lab tooling |
| SQLMap | GPL-2.0 | RangeBox and lab tooling |
| Wireshark / tshark | GPL-2.0 | RangeBox and network labs |
| Suricata | GPL-2.0 | RangeBox and network labs |
| John the Ripper | GPL-2.0 | RangeBox |
| Hydra | AGPL-3.0 | RangeBox |
| Masscan | AGPL-3.0 | RangeBox |
| Metasploit Framework | BSD-3-Clause | RangeBox `full` image |
| Impacket | Apache-2.0 | RangeBox |
| Hashcat | MIT | RangeBox |
| SecLists | MIT | RangeBox wordlists |
| zsteg | MIT | RangeBox / RemnuxBox |
| Snap7 / `libsnap7` | LGPL-3.0 | Tester sidecar (compiled from source) |
| python-snap7 | MIT | Tester sidecar |
| pycomm3 | MIT | Tester sidecar |
| asyncua | LGPL-3.0-or-later | Tester sidecar |
| Firefox ESR / Firefox | MPL-2.0 | RangeBox, UbuntuBox, RemnuxBox |
| XFCE / Xfce terminal | GPL/LGPL family | Desktop boxes |
| CyberChef | Apache-2.0 | Pinned static build bundled in the frontend image and served at `/tools/cyberchef/` |

Apache, pymodbus, PyMySQL, Flask, and the Python standard library carry
permissive licences; the GPL/AGPL/LGPL/VSL components above need their licence
texts and, where applicable, a source offer.

The **AGPL-3.0** Hydra and Masscan binaries are separate executables, not
linked into the platform. Keep them unmodified and provide the corresponding
source (Kali/Debian source packages are sufficient). Do not describe the
platform as a single combined AGPL work.

## Mixed-licence build-time PCAP generators

The following scripts import **Scapy (GPL-2.0-only)** and are therefore
distributed under **GPL-2.0-only**, not the project's PolyForm licence:

- `platform/labs/Forensics/forensics-2-1-voip-call-reconstruction/containers/evidence/generate_pcap.py`
- `platform/labs/Linux/linux-5-7-black-box-ctf/containers/server-delta/generate-pcap.py`
- `platform/labs/Network/network-1-1-packet-capture-analysis/containers/analyst/generate-pcap.py`
- `platform/labs/Network/network-1-2-http-traffic-analysis/containers/target/pcap_generator.py`
- `platform/labs/Network/network-1-2-log-correlation/containers/analyst/generate-pcap.py`
- `platform/labs/Network/network-2-1-ftp-credential-extraction/containers/analyst-workstation/generate_ftp_pcap.py`
- `platform/labs/Network/network-2-2-smtp-email-analysis/containers/analyst-workstation/generate_smtp_pcap.py`
- `platform/labs/Network/network-2-3-http-session-hijacking/containers/analyst-workstation/generate_http_pcap.py`
- `platform/labs/Network/network-2-4-dns-exfiltration/generate_dns_pcap.py`
- `platform/labs/Network/network-2-5-attack-chain-analysis/generate_attack_pcap.py`

Each file carries an `SPDX-License-Identifier: GPL-2.0-only` header. The
generated `.pcap` output is data, not a derivative work of Scapy. The GPL-2.0
text is in `THIRD_PARTY_LICENSES/GPL-2.0.txt`.

## Vendored binaries and data

| Component | Source | Obligation / note |
|-----------|--------|-------------------|
| `wstunnel` 10.5.2 (`platform/frontend/binaries/*.tar.gz`) | Erèbe / Romain Gerard | BSD-3-Clause; the licence text is inside each tarball and in `THIRD_PARTY_LICENSES/wstunnel-BSD-3-Clause.txt`. Copied into the frontend image as `/downloads/`. |
| SecLists wordlists | Daniel Miessler / SecLists | MIT. Used in RangeBox. |
| `rockyou-75.txt` | Kali/SecLists local wordlist | Not downloaded or vendored by this project. If an operator uses a breach-derived wordlist supplied by Kali, review the privacy/legal basis before redistributing it; prefer a synthetic or clearly licensed list. |
| `memdump.7z` / `memdump.mem` | Sam Bowne, [samsclass.info](https://samsclass.info/121/proj/) | Windows Server 2008 memory-analysis training image. No explicit open-source licence was found at the source. It is downloaded at image-build time for isolated classroom use, not vendored in this repository. Treat it as all-rights-reserved third-party material and obtain permission before redistributing the image outside your course. |
| Microsoft Windows symbol table (`ntkrpamp.pdb`) | Microsoft public symbol server | Not vendored in this repository. The memory-lab Dockerfile generates the Volatility JSON at image-build time from Microsoft's symbol server. Microsoft's symbol terms do not grant redistribution rights; the operator building the image accepts those terms. Review the terms before publishing a prebuilt image. |
| VoIP lab capture and audio | Generated by `platform/labs/Forensics/forensics-2-1-voip-call-reconstruction/containers/evidence/generate_pcap.py` | Original synthetic training data created for this project. The transcript is an original accessibility aid for that audio. |
| Workbook PCAPs | Generated by the build-time PCAP generators listed above | Synthetic training data; the generators that use Scapy are GPL-2.0-only. |

The memory lab's `case_brief.txt` and the workbook page repeat the Samsclass
attribution so learners can see where the evidence came from.

## `.opencode/skills` (development tooling)

`.opencode/skills/` is repository tooling, not part of the runtime image.

| Skill | Licence / source |
|-------|------------------|
| `opencyberrange-*`, `education-support-technologist` | Original project content, PolyForm Noncommercial 1.0.0 |
| `banner-design`, `brand`, `design`, `design-system`, `slides` | MIT, Claudekit |
| `ui-styling` | Apache-2.0 per its `LICENSE.txt`; upstream Claudekit metadata also declares MIT. This build follows the `LICENSE.txt`. |
| `ui-ux-pro-max` | MIT, Copyright (c) 2024 Next Level Builder |

The Claudekit and Next Level Builder skills are third-party development tools.
Keep their notices if you redistribute the repository or the skills.

## Notice-sensitive components

Pay particular attention to these, because a permissive-licence checklist alone
will miss them:

- `psycopg` (v3) — LGPL-3.0-only. Include the licence and enough information to
  replace/relink the library.
- `fpdf2` — LGPL-3.0-only. Include the licence and enough information to
  replace/relink the library.
- `@novnc/novnc` — MPL-2.0. Include the licence; if you modify MPL-covered
  files, make those files available under MPL-2.0.
- `dompurify` — MPL-2.0 OR Apache-2.0. This build uses Apache-2.0.
- `certifi` and `pathspec` — MPL-2.0. Include the licence notice.
- `lightningcss` — MPL-2.0 (build tooling only).
- Scapy — GPL-2.0-only; the build-time generators are GPL-2.0-only.
- Hydra and Masscan — AGPL-3.0; keep unmodified and provide source.
- Volatility 3 — VSL-1.0; keep the licence and source-availability notice.
- Snap7 and asyncua — LGPL-3.0 family; include the licence and source path.

## Container source offers

For GPL/AGPL/LGPL components distributed in container images, the corresponding
source is available from the distribution used to build the image:

- Debian: <https://www.debian.org/source/>
- Ubuntu: <https://launchpad.net/ubuntu/+source>
- Kali: <https://www.kali.org/docs/policy/kali-linux-open-source-policy/> and
  <https://pkg.kali.org/>
- Alpine: <https://git.alpinelinux.org/>
- REMnux: <https://docs.remnux.org/>
- MySQL: <https://dev.mysql.com/downloads/mysql/>
- PHP: <https://www.php.net/downloads>
- Valkey 9.1: <https://github.com/valkey-io/valkey>
- INetSim: <https://www.inetsim.org/>
- OpenWrt: <https://github.com/openwrt/openwrt>
- Snap7: <https://snap7.sourceforge.net/>
- Volatility 3: <https://github.com/volatilityfoundation/volatility3>
- Hydra: <https://github.com/vanhauser-thc/thc-hydra>
- Masscan: <https://github.com/robertdavidgraham/masscan>

If you publish prebuilt images, include the licence texts and a written offer
to provide the corresponding source for the GPL/AGPL/LGPL components.

## Suggested repository layout

The notice-sensitive licence texts are included here:

```text
LICENSE
NOTICE
LICENSING.md
BUILD_NOTICE.md
THIRD_PARTY_NOTICES.md
THIRD_PARTY_LICENSES/
  fpdf2-LGPL-3.0.txt
  psycopg3-LGPL-3.0.txt
  novnc-MPL-2.0.txt
  dompurify-MPL-2.0-OR-Apache-2.0.txt
  certifi-MPL-2.0.txt
  pathspec-MPL-2.0.txt
  wstunnel-BSD-3-Clause.txt
  valkey-BSD-3-Clause.txt
  GPL-2.0.txt
  LGPL-2.1.txt
  LGPL-3.0.txt
  lucide-ISC.txt
  feather-MIT.txt
  curl.txt
  jq-MIT.txt
  PSF-2.0.txt
  BIND-MPL-2.0.txt
```

Add the full licence text for any additional component you distribute. A
source-only archive has a smaller obligation than a built container image that
bundles every dependency.

---

_This inventory was prepared with AI assistance and reviewed as part of the
updated build. It is not legal advice. Verify it against the exact versions you
ship._
