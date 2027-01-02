# Ecosystem tooling map

This page places the shared security, identity, network, platform, and privacy
tools in the project that should own them. It is deliberately a map, not a
mandate: a tool can appear in more than one project when the projects use it for
different jobs.

## Training lab stack

The dev-only training stack lives in `deploy/ecosystem-test/` and is documented
in `docs/TRAINING-ECOSYSTEM.md`. It runs Moodle, Authentik, NetBox, Ralph, and
Fleet with synthetic data so capstones can be exercised across realistic tools.
For optional self-hosted Wazuh/WAF, Security Onion, MobSF, GOAD, and local AI
SOC triage, see [`HOMELAB-EXTERNAL-TRACKS.md`](HOMELAB-EXTERNAL-TRACKS.md). The
optional advisory triage helper is in
[`services/soc-copilot/`](../services/soc-copilot/README.md).
It is never deployed to production and never receives production credentials or
records. OpenIAM is fetched separately as its own compose stack.

## Project roles

| Project | Primary job | What it should own |
|---|---|---|
| **OpenCyberRange (OCR)** | Teaching and workforce development | Lab tracks, NICE mapping, readiness evidence, instructor workflows, learner-facing practice |
| **OpenGRC** | Governance, risk, and compliance | Control catalogue, framework mapping, evidence requests, audits, exceptions, training-to-control links |
| **OpenDetectionEngine / OpenDLP** | Data discovery, classification, and protection | Data sources, classifiers, DLP policy, discovery evidence, classification reports |
| **DefectDojo** | Vulnerability and finding management | Finding ingestion, cross-scanner deduplication, exploitability ranking, SLA and remediation tracking |
| **Steampipe / Powerpipe** | Read-only cloud and SaaS inventory | Scheduled SQL collection, benchmark results, configuration evidence snapshots |
| **Prowler** | Cloud security assessment | Multi-cloud posture checks, compliance-framework evidence, prioritized findings, OCSF/SARIF export |
| **Cloudsplaining** | AWS IAM least-privilege analysis | Wildcard and resource-exposure findings, privilege-escalation paths, risk-prioritized report, exclusions |
| **OpenSearch / OpenSearch Dashboards** | Log search and analytics | Indexed security events, dashboards, saved searches, detection and audit evidence |
| **TruffleHog** | Secret discovery | Verified and unverified secret findings, filesystem and repository scans, JSON/JSONL evidence |
| **OWASP Threat Dragon** | Threat modeling | STRIDE and LINDDUN diagrams, trust boundaries, data flows, versioned threat-model files |
| **Cloud Custodian** | Cloud guardrails and remediation | Policy-as-code filters/actions, lab-account TTL, tag enforcement, public-exposure remediation, dry-run evidence |
| **Sigstore / Cosign** | Supply-chain trust | Keyless artifact signing, provenance attestations, transparency-log evidence, release verification |
| **Artifact Keeper** | Artifact registry and supply-chain cache | Local, proxy, and virtual repositories for Docker, PyPI, npm, and 40+ formats; Trivy/Grype scan and quarantine records; supply-chain lab target |
| **OpenMetadata** | Metadata authority | Classification, ownership, lineage, jurisdiction, retention, controls, policy context |
| **OPA** | Policy decision engine | Versioned policy bundles, allow/deny/mask/approval decisions, decision audit records |
| **OpenEMR / DRButler** | Clinical operations | PHI protection, identity, endpoint compliance, vendor risk, HIPAA evidence, clinician workflow |
| **Ralph** | Asset inventory | Asset ownership, lifecycle, network/device inventory |
| **Fleet** | Endpoint management | Device posture, OS/package state, endpoint compliance evidence |
| **Velociraptor** | Endpoint DFIR and hunting | VQL hunts, artifact collection, offline collectors, timeline evidence, scoped response |

## Tool map

| Capability | Tools | OCR | OpenGRC | OpenDetectionEngine | OpenEMR |
|---|---|---|---|---|---|
| Identity and SSO | Authentik, Keycloak, OpenIAM | Authentik for operational SSO; Keycloak and OpenIAM as IAM labs | Authentik SSO; OpenIAM access reviews and certification evidence | Authentik SSO; OpenIAM role/lifecycle evidence | Authentik SSO; OpenIAM access reviews for clinical roles |
| Network source of truth | NetBox | NENG01 lab; topology/inventory exercises | Asset and control scope references | Data-source network context | Clinical network and device inventory reference |
| DNS services and filtering | Technitium DNS | **Lab target only** for `network-0-2-dns-basics` and zone/record exercises; optional blocklist demonstration | Evidence produced by a learner in a lab, not a platform dependency | DNS sinkhole and resolver telemetry for test traffic | DNS filtering evidence from a lab exercise |
| Network monitoring | LibreNMS | NENG02 lab | Availability control evidence | Sensor/source health | Clinical network availability evidence |
| Config backup/drift | Oxidized, NAPALM | NENG03/NENG07 labs | Change-management evidence | Collector configuration evidence | Network device change evidence |
| Firewall/segmentation | OPNsense, pfSense | NENG04 lab | Network control evidence | Sensor segmentation evidence | Clinical segmentation and PHI boundary evidence |
| NAC / zero trust | PacketFence | NENG05 lab | Access-control evidence | Sensor/collector onboarding | Clinical device onboarding and access evidence |
| Virtual switching | Open vSwitch, Mininet | NENG08 lab | Lab/reference topology only | Test topology only | Test topology only |
| Endpoint detection | Wazuh, Sysmon, Fail2Ban, Lynis | SOC01/SOC04/SOC07 labs | Endpoint control evidence | Collector host hardening | Clinical endpoint compliance |
| Network detection | Suricata, Zeek, Security Onion | SOC02/SOC03/SOC08 labs | Detection-control evidence | Sensor detection evidence | Clinical network monitoring evidence |
| Full packet capture / NSM | Arkime | network-2-7 indexed session triage lab | Aggregate session evidence and links; no PCAP or payload (OpenGRC ADR 0060) | Sensor context | Clinical network investigation reference |
| Web/VM scanning | OpenVAS, Nessus, Nikto, OWASP ZAP, Nuclei | Web application security labs, the ZAP and Nuclei scan planners, and `web-11-11-zap-baseline-triage` | Vulnerability-management control evidence | Web service exposure evidence | Clinical web app vulnerability evidence |
| Source attack-surface inventory | OWASP Noir | Source-side endpoint inventory for the `web-11-1-api-inventory` extension and code-review labs; instructor demo by default | Endpoint inventory to bound a connector review | Route list for test harnesses | Route inventory for a clinical app review |
| Asset ownership | Ralph, NetBox | Asset ownership report | Asset/control scope | Data-source ownership | Clinical asset ownership |
| Endpoint compliance | Fleet | Endpoint compliance report | Control evidence | Collector posture | Clinical device posture |
| Containers/Kubernetes | Docker, Kubernetes, Cilium, Calico, Istio | PLAT01/PLAT02/PLAT06/PLAT07/PLAT08 labs | SDLC and platform control evidence | Collector deployment | Clinical service platform evidence |
| CI/CD and code quality | GitHub Actions, GitLab CI, SonarQube, OWASP Dependency-Check, ScanCode | PLAT03 lab | Build/release control evidence | Build pipeline evidence | Build pipeline and vendor evidence |
| Data classification/DLP | OpenDLP, OpenMetadata | Privacy labels and export classification | Privacy/control evidence | Core classification and DLP | PHI classification and DLP evidence |
| Vulnerability management | DefectDojo, OpenVAS, Trivy, Grype | Vulnerability labs and remediation exercises | Risk, control, and SLA evidence | Scanner findings and exposure context | Clinical application and vendor vulnerability evidence |
| Cloud/SaaS configuration evidence | Steampipe, Powerpipe | Cloud and SaaS security labs | Benchmark and control evidence snapshots | Cloud data-source and exposure context | Cloud-hosted PHI configuration evidence |
| Cloud security assessment | Prowler (primary), ScoutSuite (optional comparison) | Cloud assessment labs; sandbox scan and triage | Benchmark, ThreatScore, and framework evidence | Cloud exposure evidence | Cloud-hosted PHI posture evidence |
| Cloud IAM least-privilege analysis | Cloudsplaining, Policy Sentry | IAM policy labs and privilege-escalation review | IAM risk evidence and exceptions | Identity exposure context | Clinical role and access-key evidence |
| Secrets discovery | TruffleHog, Gitleaks | Secret-scanning labs and release checks | Secret exposure evidence and rotation tickets | Collector and policy-bundle secret checks | PHI credential and key exposure evidence |
| Threat modeling | OWASP Threat Dragon | Design review and secure-architecture labs | Threat-model evidence linked to controls | Data-flow and trust-boundary review | PHI data-flow and access-path models |
| Log search and analytics | OpenSearch, OpenSearch Dashboards, Wazuh | Detection, triage, and hunting labs | Audit-log search and evidence packs | Event search and DLP correlation | PHI access-log search |
| Endpoint DFIR and hunting | Velociraptor, Wazuh, Fleet | DFIR labs, VQL hunts, artifact collection | Forensic evidence and control testing | Endpoint evidence for data exposure | Clinical endpoint DFIR |
| Cloud guardrails and remediation | Cloud Custodian, OPA | Cloud lab guardrails, TTL, and cleanup | Cloud control evidence and exceptions | Cloud data-source protection context | Cloud-hosted PHI guardrails |
| Supply-chain trust | Sigstore, Cosign, Syft | Release signing and verification labs | Build and release control evidence | Collector and policy-bundle verification | Vendor artifact and image verification |
| Artifact registry and cache | Artifact Keeper | Dev mirror for Docker/PyPI/npm and the supply-chain labs; scan and quarantine evidence | Evidence for SMALLBIZ-07 (scan grades, SBOM and artifact hashes) | Registry source for detector and policy artifacts | Vendor image and package verification |
| Metadata and policy context | OpenMetadata, OPA, Authentik | Learner and lab metadata context | Decision evidence and policy version | Classification and policy context | PHI policy context and access decisions |
| Privacy and reporting | Shared role model | Privacy office and auditor dashboards | Evidence requests and audit packs | Classification and discovery reports | PHI access and retention evidence |
| Graph and topology visualization | Cytoscape, Cytoscape.js, Gephi | Lab and network topology maps; OSINT link analysis | Data and metadata connection maps; AI call graphs | Source and traffic context | Clinical data-flow maps |

Technitium DNS is **only for labs**. It is not part of the platform stack: no
compose service, no shared resolver, no dependency of the backend, frontend, or
OpenGRC. A lab may launch it as a scoped container target. It must never become
the platform resolver, because it would see every egress lookup and sit in front
of the egress controls. The web console ships with auto-login `admin`/`admin` on
port 5380 — set a real password, bind the console to the lab network only, and
export aggregate query counts rather than per-learner lookups. It is GPL-3.0, so
the official image is pulled at build time with its source offer, never linked
into our code.

Arkime is a full-packet store, not an IDS. In OCR it runs as a lab-scoped
viewer over OpenSearch with a synthetic capture; the analyst role cannot
download the PCAP. OpenGRC consumes aggregate session evidence and a session
reference only. See `docs/DETECTION-ENGINEERING-PATHWAY.md` (DET-08) and the
`network-2-7-arkime-session-triage` lab.

OWASP ZAP is a desktop scanner. OCR exposes a first-party scan planner in the
Tools panel and uses ZAP in the `web-11-11-zap-baseline-triage` Web lab; the
planner does not bundle or run ZAP. See `docs/ZAP-SCAN-PLANNER.md`.

BunkerWeb is an optional, digest-pinned edge WAF evaluated outside the platform
Compose project; the platform does not link or redistribute its AGPL-3.0 code.
See `docs/BUNKERWEB-WAF.md`, `deploy/bunkerweb/`, and the `web-13-*` labs.
Cloud-security tool categories from the AWS arsenal list are mapped in
`docs/AWS-SECURITY-TOOLS-COMPANION.md`; static-analysis tooling reading is
registered in `docs/LEARNING-RESOURCES.md`. Neither adds a runtime dependency.

Nuclei is a template-driven scanner. OCR exposes a first-party Nuclei scan
planner in the Tools panel that produces a single-target, template-scoped
command with no OAST callbacks, no update checks, and conservative limits; the
planner does not bundle, download, or run Nuclei. See
`docs/NUCLEI-SCAN-PLANNER.md`.

### Localization, scenario, and content tooling

These are supporting tools, not runtime dependencies. Each feeds the others by
file or template, never by a shared database.

| Capability | Tools | OCR | OpenGRC | Boundary |
|---|---|---|---|---|
| Translation management | Weblate (GPL-3.0) | UI and workbook translation workflow; glossary sync | Policy and UI strings in French and Spanish | Separate host, Authentik SSO, no learner text |
| Machine-translation drafts | LibreTranslate (AGPL-3.0), Argos (MIT) | Draft strings for human review only | Draft policy text | Self-hosted, no egress, human approval before publication |
| Terminology | OQLF, TERMIUM Plus, FundéuRAE, IATE | Glossary authority | Control and policy wording in both languages | Attribution per source |
| Tabletop runner | OpenAEV Community (Apache-2.0) | Facilitated leadership sessions | Receives the after-action report and remediation tasks | Export-only interop; no embedding, no shared identity |
| Risk method | Cyber Centre ITSP.10.033, TRA-1 (GoC) | Leadership modules and the risk register | Risk register schema and control mapping | Cite; commercial reproduction needs permission |
| Scenario content | CISA CTEP (public domain), NCSC Exercise in a Box (OGL v3), B.C. TTX (Crown) | Leadership and awareness exercises | Templates for incident and risk records | Licence per source; B.C. reference only |
| Shared object catalogue | MOSP model (AGPL-3.0) | Scenario, inject, and control objects | Control library | In-repo YAML with licence metadata, validated in CI; no MOSP service |
| Threat modelling | OWASP pytm (MIT; CAPEC under MITRE terms) | Technical lab plus leadership injects | Threat models linked to controls | Outputs only |
| Localization QA | `vue-i18n`, ICU formatting, `check-ui-strings.mjs` | UI catalogue gate | Translated policy pages | No curriculum prose in UI catalogues |

Two rules keep this sane:

1. **Every shared object carries `source` and `licence`.** A commercial edition
   filters on that field rather than on a reviewer's memory.
2. **AGPL tools stay on their own host.** Weblate, LibreTranslate, and OpenAEV
   are useful; none belongs inside the range host or the OpenGRC database.

### Awareness, patching, and the identity bus

| Capability | Tool | OpenGRC | OCR | Boundary |
|---|---|---|---|---|
| Phishing and awareness campaigns | Gophish | Campaign templates, aggregate click/report rates as awareness evidence | Phishing-recognition labs, `beginning-cybersecurity-4-3-phishing-simulation-operations` (campaign safety, aggregate-only OpenGRC AT-2 evidence), and leadership injects | Fictional recipients only; no real staff addresses; consent and allowlist before any send |
| Vishing and voicemail awareness | Custom vishing runner (HTTP/Twilio adapters) + synthetic audio | Aggregate `vishing-awareness/v1` evidence for AT-2(3) Social Engineering and Mining | Vishing/voicemail awareness lab and approved simulation scripts | Consent/allowlist and owned caller ID only; no caller-ID spoofing, voice cloning, credential capture or recipient recordings |
| Patch and version compliance | PatchMon | Patch status, exceptions, and SLA evidence | Patch-management labs and the "cost of delay" scenario | Read-only evidence; no agent on learner devices |
| Identity bus | Authentik | SSO for OpenGRC and its tools | SSO for the platform | One IdP for Gophish, PatchMon, Weblate, and OpenAEV too; no second password store |

Gophish and PatchMon produce **aggregates and status**, never recipient-level rows,
when their output crosses into OpenGRC or a leadership report. A campaign that
names an employee is an HR record, not training evidence.

### Proposed: graph visualization across the ecosystem

**Status: proposal, not built.** Cytoscape is the general graph platform;
Cytoscape.js (MIT) is the embeddable option for the OCR web app, and Gephi is
the analyst alternative for link analysis.

- **Lab and network topology.** Build a graph from `lab.yaml` and the compose
  files: nodes are labs, services, and targets; edges are shared networks and
  allow rules. An instructor gets a diagram of a track or a capstone without
  hand-drawing it.
- **OpenGRC data and metadata connections.** Export stable identifiers and
  aggregate counts — asset, control, evidence request, framework, period — into
  a graph. OpenGRC remains the system of record; OCR exports links and hashes,
  never learner rows.
- **AI movement, server to server.** The Open Compliance client records which
  service called which model endpoint, for what purpose, under which control,
  with a timestamp and a request hash. Cytoscape renders the call graph and
  OpenGRC holds the control and evidence links. No prompts, payloads, learner
  data, or model output are in the graph. It is a reporting surface, not a
  monitoring agent.

Privacy and licensing: aggregate metadata only; no learner rows, prompts, or
payloads. Cytoscape desktop is LGPL-2.1 (keep the notice and source access if
bundled); Cytoscape.js is MIT and is the preferred in-app library. The registry
entry is in `platform/backend/app/data/external-datasets.yaml`.

### Cloud assessment selection

Use **Prowler** as the default cloud posture assessor. It is Apache-2.0, actively
maintained, covers AWS, Azure, GCP, Kubernetes, M365, and GitHub, and exports
OCSF, JSON, SARIF, and HTML. Run the CLI against a sandbox account. Do not deploy
the local server (Django, PostgreSQL, Valkey, Neo4j) on the teaching host; it is
heavier than the assessment itself.

**ScoutSuite** is a useful point-in-time comparison and a clear teaching report,
but it is GPL-2.0. Keep it as an optional lab container, not a platform
dependency, and provide source if the image is distributed. Do not run it and
Prowler as competing authorities in the same workflow.

**Cloudsplaining** is the IAM specialist. Use it for every AWS IAM lab and for
the privilege-escalation review. It is BSD-3-Clause and its report is evidence,
not a control.

**OpenSearch** is the search and analytics layer. Reuse the Wazuh indexer rather
than adding a second cluster; a single-node development cluster needs roughly
2 GB of heap. It indexes evidence but does not own retention or authorization.

**TruffleHog** is the secret-discovery specialist. Run it with
`--no-verification` in an offline lab, or with verification only against a
sandbox account. It reports; it does not rotate. Route findings to DefectDojo
and rotate the credential.

**OWASP Threat Dragon** is design-time evidence. Keep the threat model with the
change or finding it supports; it does not enforce anything at runtime.

## Enforcement boundaries

The tools overlap in vocabulary but not in authority. Keep these boundaries
explicit so a query tool never becomes an enforcement engine and a policy engine
never becomes a scanner.

| Layer | Tools | Allowed role | Not allowed |
|---|---|---|---|
| Observe | Steampipe, Powerpipe, OpenMetadata, Ralph, NetBox, Fleet, Wazuh, Velociraptor, OpenDLP | Scheduled read-only collection and evidence snapshots | Synchronous request-path dependency or system of record |
| Assess | Prowler, Cloudsplaining, ScoutSuite | Read-only posture and IAM assessment; findings exported with evidence | Continuous system of record, authorization, or remediation |
| Search and analyze | OpenSearch, OpenSearch Dashboards | Indexed evidence, dashboards, saved searches, detection queries | Authorizing access, mutating resources, or replacing OpenGRC and DefectDojo |
| Decide | OPA, Authentik, OpenCyberRange context service | Application and data authorization, identity, policy decisions | Mutating cloud resources |
| Enforce cloud | Cloud Custodian | Scoped remediation in lab or sandbox accounts after dry-run and approval | Production remediation without approval, change window, and audit record |
| Track findings | DefectDojo | Deduplicate, rank, assign, SLA, retest | Owning control, risk, or exception decisions |
| Govern | OpenGRC | Controls, risks, evidence requests, exceptions, audits | Running scanners or storing raw secrets |
| Trust | Sigstore, Cosign | Sign and verify artifacts, provenance, and transparency-log entries | Replacing access control or runtime authorization |
| Train | OpenCyberRange | Labs, readiness evidence, instructor workflows | Production data or real credentials |

### Data flow

```text
Steampipe / Powerpipe ─┐
OpenDLP / OpenMetadata ─┼─> DefectDojo ──> OpenGRC
Cloud Custodian ────────┘        │
                                 └─> remediation, retest, SLA evidence

OpenMetadata ──> context service ──> OPA ──> OCR / OpenGRC / OpenDLP
Sigstore ──────> verify release artifacts, SBOMs, and policy bundles
```

### Rules

1. **Steampipe is read-only.** It observes cloud and SaaS APIs; it never becomes
   the system of record or an inline dependency.
2. **Cloud Custodian is the only tool allowed to mutate cloud resources.** Run
   `--dry-run` first, scope credentials to a lab or sandbox account, require an
   approval for any non-dry-run action, and record the policy version, target,
   before/after state, actor, and evidence hash.
3. **OPA decides application and data actions.** It does not remediate cloud
   resources; Cloud Custodian does not authorize learner exports.
4. **DefectDojo tracks findings.** OpenGRC consumes the aggregate evidence and
   owns the risk, control, exception, and audit decision.
5. **Sigstore is a release gate.** Verify signatures and provenance before a
   deploy or a policy-bundle load, not on every learner request.
6. **No synchronous collector calls in the request path.** Materialize evidence
   on a schedule and serve the last reviewed snapshot.
7. **Every automated action is attributable.** Actor, policy version, target,
   before/after, approval, and evidence hash are mandatory.
8. **Prowler assesses; Steampipe observes.** Prowler runs a point-in-time,
   read-only scan against a sandbox account and exports findings. Steampipe
   remains the queryable inventory. Neither mutates a resource.
9. **Cloudsplaining is IAM analysis, not an IAM control.** Its report is
   evidence for DefectDojo and OpenGRC; it never edits a policy. Remediation is
   a reviewed change, and Cloud Custodian is the only automated mutator.
10. **OpenSearch is the analytics layer, not the authority.** Wazuh or another
    collector owns ingestion and retention; OpenSearch indexes and queries the
    evidence. Do not make a learner request depend on a live OpenSearch query.
11. **TruffleHog finds secrets; it does not rotate them.** A finding goes to
    DefectDojo, the owner rotates or revokes the credential, and the scan is
    repeated. Never print a live secret in a report.
12. **Threat Dragon is design-time evidence.** A threat model supports a
    change, control, or finding; it is not runtime authorization and it does
    not replace a scanner.

## Identity architecture

```text
                    OpenIAM
             (identity governance)

                         |
                         v

                   Authentik
              (primary identity)

        /          |          |          \
   OpenCyberRange  OpenGRC  OpenDetection  OpenEMR

                         |
                         v

                     Keycloak
           (advanced federation lab)
```

Authentik is the operational SSO platform. Keycloak is an advanced lab and
reference environment. OpenIAM owns lifecycle, provisioning, access review,
certification, and segregation of duties.

## Shared reporting model

All four projects should use the same boundaries:

- **Privacy office** sees aggregate inventory, consent, retention, erasure,
  minor safeguards, processor inventory, and classification evidence.
- **Auditor** sees evidence-bound manifests, access reviews, change ledgers,
  control coverage, and exceptions.
- **Mentor** sees assigned learners only: progress, readiness, context, actions,
  outcomes, and follow-ups.
- **Teaching assistant** sees assigned-course lab health, stuck learners, hint
  and attempt patterns, and delegated feedback queues.
- **Administrator** sees platform health, backups, security events, tenant
  isolation, and access inventory.

No report should make a grade, admission, employment, or disciplinary decision.
Use small-cell suppression, purpose-bound access, export labels, and access
audit events.

## Shared visual and design rules

- Summary first, detail on request.
- One primary action per view.
- Use the project's component system; do not import a foreign CSS framework into
  a Laravel/Filament, Django, or PHP application just for visual parity.
- Share tokens and guidance, not a single implementation.
- Accessible by keyboard, screen reader, colour independence, and small screens.
- Exports carry purpose, owner, audience, retention, and classification.
- Privacy and audit views are quiet, dense, and evidence-led, not marketing
  dashboards.

## Adoption order

1. Shared identity: Authentik for SSO, then OpenIAM for access reviews.
2. Shared evidence vocabulary: NICE mappings in OCR, control IDs in OpenGRC,
   classification labels in OpenDLP, PHI categories in OpenEMR.
3. Shared reporting boundaries: privacy, auditor, mentor, teaching assistant,
   administrator.
4. Shared CI gates: SonarQube, Dependency-Check, ScanCode, signed artifacts.
5. Shared network/asset context: NetBox to Ralph, LibreNMS/Oxidized/NAPALM for
   operational evidence, Fleet for endpoint posture.

## Container/runtime tooling evaluation (2027-01-02)

Evaluated ctop, gVisor, Moby, Kong, Rancher and BunkerWeb for fit with the
Proxmox + Docker/Compose stack and OpenCyberRange.

- **gVisor:** potential opt-in CPU-only sandbox runtime for untrusted
  OpenCyberRange simulator/parser/benchmark workers. Not for GPU Ollama, ARTEX
  Docker-socket runners, or core infrastructure. Pilot on OCR-v2 was attempted
  (runsc release 20261231.0, checksum verified) but blocked by lack of sudo to
  install `/usr/local/bin/runsc`, update Docker `daemon.json`, and restart
  Docker; rootless OCI smoke failed (`/proc/self/exe: permission denied`).
  No runtime change was applied. Requires an admin maintenance window and
  per-lab compatibility testing before any OCR use.
- **ctop:** admin-only convenience; installed on VM 1088 only (not on OCR/lab
  hosts) because it needs Docker socket access. Existing cAdvisor/Grafana/
  lab-status/Docker Ops remain the monitoring path.
- **Moby:** Docker Engine is already Moby upstream; no deployment change.
- **Kong:** deferred; current `ollama-guard` provides path filtering, rate
  limits, body caps, metrics and optional token auth. Revisit only if API
  gateway requirements grow.
- **Rancher:** not applicable; no Kubernetes cluster and no migration planned.
- **BunkerWeb:** loopback staging pilot completed on OCR-v2 using pinned
  `bunkerweb-all-in-one` 1.6.20 against a disposable nginx fixture: ready in
  ~20 s, baseline HTTP 200 with security headers, SQLi/XSS query probes
  returned 429 and path traversal 404; containers/network were removed after
  the test. It is not integrated with NPM, Authentik or OPNsense/SNI, which
  remain the production edge; any real deployment needs a maintenance window
  to validate proxy/auth/cert/WebSocket behavior.

No persistent OCR runtime, edge or orchestrator configuration was changed by
this evaluation.

