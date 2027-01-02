# External resource evaluation - January 2027

Status: **evaluation and decision record** for external repositories and
learning resources suggested during the January 2027 planning pass. This page
records licence, usefulness, security, effort, and the decision for each item so
future sessions do not re-litigate the same links.

Evaluation date: 2027-01-01. Live metadata (stars, licences, last push) was read
from the GitHub API on that date; re-check before any future submission or
vendoring decision.

## Summary matrix

| # | Resource | Licence | Usefulness to OpenCyberRange | Decision |
|---|---|---|---|---|
| 1 | [bunkerity/bunkerweb](https://github.com/bunkerity/bunkerweb) | AGPL-3.0 | **High** - optional edge WAF and WAF teaching labs | **Adopted as optional edge + 3 labs** (`deploy/bunkerweb/`, `docs/BUNKERWEB-WAF.md`, `web-13-1..3`) |
| 2 | [infosecn1nja/AD-Attack-Defense](https://github.com/infosecn1nja/AD-Attack-Defense) | **No licence declared** - all rights reserved | **Medium-high** - AD TTP topic map and gap analysis | **Link-only companion + 2 new AD labs** (`windows-11-11`, `windows-11-12`, `docs/AD-ATTACK-DEFENSE-COMPANION.md`) |
| 3 | [toniblyx/my-arsenal-of-aws-security-tools](https://github.com/toniblyx/my-arsenal-of-aws-security-tools) | Apache-2.0 | **Medium** - cloud-security tool taxonomy aligned to simulated-cloud plan | **Link-only companion** (`docs/AWS-SECURITY-TOOLS-COMPANION.md`); no new cloud labs this pass |
| 4 | [OWASP/ASVS 4.0](https://github.com/OWASP/ASVS/tree/master/4.0) | CC-BY-SA-4.0 | **High** - assurance and curriculum mapping standard | **Adopted as derived chapter map** (`docs/OWASP-ASVS-4.0-LAB-MAP.md`, `platform/backend/app/data/asvs-4.0-lab-map.yaml`, `test_asvs_lab_map.py`) |
| 5 | [OWASP Testing Project archive](https://archive.owasp.org/index.php/OWASP_Testing_Project) | Archived OWASP wiki content; reference only | **Low-medium** - historical methodology, superseded by WSTG/ASVS | **Reference-only entry** in learning resources; no content copied |
| 6 | [j00ru/ctf-tasks](https://github.com/j00ru/ctf-tasks) | Apache-2.0 | **Low today** - advanced binary/kernel exploitation, no pwn track or Windows kernel lab support | **External practice link only**; revisit if an advanced exploitation track is proposed |
| 7 | [hshrzd - How to start RE/malware analysis?](https://hshrzd.wordpress.com/how-to-start/) | No explicit licence on blog - link-only | **High as learner reading** for Malware/Forensics tracks | **Added to learning-resources register** as link-only |
| 8 | [caesar0301/awesome-pcaptools](https://github.com/caesar0301/awesome-pcaptools) | CC0-1.0 | **Medium as reference** - PCAP/network traffic tooling | **Reference-only** in learning resources; not a submission target (scope is PCAP tools) |
| 9 | [qazbnm456/awesome-web-security](https://github.com/qazbnm456/awesome-web-security) | CC0-1.0 (per README) | **High as reading/tooling reference**; weak listing fit for a multi-track range | **Reference register**; optional listing proposal via its issue form, not a direct PR |
| 10 | [joe-shenouda/awesome-cyber-skills](https://github.com/joe-shenouda/awesome-cyber-skills) | CC0-1.0 | **Very high** - hands-on environments and a competitor/gap benchmark; best listing target | **Reference register + listing submission kit** (`docs/AWESOME-LIST-SUBMISSIONS.md`) |
| 11 | [devsecops/awesome-devsecops](https://github.com/devsecops/awesome-devsecops) | CC0-1.0 | **Medium-low** - inactive since May 2024; free/open-source wording needs care with PolyForm Noncommercial | **Reference-only**; low-priority optional listing |
| 12 | [jivoi/awesome-osint](https://github.com/jivoi/awesome-osint) | CC-BY-SA-4.0 | **High for OSINT/footprint reading**; already many OSINT references in repo | **Added to OSINT external indexes register**; link-only |
| 13 | [wtsxDev/reverse-engineering](https://github.com/wtsxDev/reverse-engineering) | **No licence declared** - all rights reserved | **Medium** - RE books/courses/tools list aligned to Malware/Forensics reading | **Link-only learning resource**; no text or link list copied |
| 14 | [analysis-tools-dev/static-analysis](https://github.com/analysis-tools-dev/static-analysis) | MIT | **Medium-high** - SAST/linter tooling map for DevSecOps, Software Security, Platform tracks | **Link-only reference** in learning resources and companion notes; potential future tool-catalogue enrichment |

## Detailed notes

### 1. BunkerWeb

- **What it is:** open-source WAF and reverse proxy on NGINX with ModSecurity
  and OWASP CRS; release `1.6.20` (December 2026); Docker, Swarm, Kubernetes,
  and Linux integrations; AGPL-3.0.
- **Why useful:** gives the platform an optional generic signature layer and
  gives learners a concrete WAF tuning and incident-triage sequence. The
  platform's own nginx already sets headers, CSP, cookies, crawler blocking, and
  rate limits; BunkerWeb adds defense in depth only.
- **Security / licence:** AGPL-3.0 is acceptable only as a separate, unmodified
  container reached over the network. Do not copy its source into this
  repository or link it into the backend. If modified and offered as a network
  service, publish the corresponding source. The optional stack pins the image
  by digest, uses a read-only filesystem, drops all capabilities, keeps the
  scheduler API on a private subnet, and starts ModSecurity in detect-only mode
  because learner answers intentionally look like attack payloads.
- **Implemented:** `deploy/bunkerweb/docker-compose.yml`, `.env.example`,
  `README.md`, `docs/BUNKERWEB-WAF.md`, and labs `web-13-1-bunkerweb-edge-baseline-tuning`,
  `web-13-2-bunkerweb-crs-tuning-exceptions`, `web-13-3-bunkerweb-edge-incident-triage`.
  Tests: `platform/backend/tests/test_bunkerweb_edge.py`.
- **Remaining:** live host evaluation of the optional edge stack and a live
  learner walkthrough of the three labs. The labs use the shared offline
  simulator and are deterministic; they do not require the BunkerWeb image.

### 2. AD-Attack-Defense

- **What it is:** a curated AD attack/defence kill-chain reading list (single
  README, last pushed July 2025) covering discovery, privilege escalation,
  defence evasion, credential dumping, lateral movement, persistence, and
  detection.
- **Why useful:** it is a ready-made topic checklist for the AD pathway. It
  confirmed gaps around trust/SIDHistory and GPO/SYSVOL persistence, which are
  now authored as `windows-11-11-ad-trust-sidhistory` and
  `windows-11-12-ad-gpo-persistence`.
- **Licence:** no licence file and GitHub reports no licence, so it is
  all-rights-reserved. Link only; do not copy its annotations or list.
- **Implemented:** two new labs, pathway module mappings in `ad-pathway.yaml`,
  docs update in `ACTIVE-DIRECTORY-PATHWAY.md`, and
  `docs/AD-ATTACK-DEFENSE-COMPANION.md`.
- **Remaining gaps:** NTLM coercion/relay, sAMAccountName spoofing, Zerologon
  history, ADFS/AD Connect, and live domain-controller labs remain reference
  only; see the companion map.

### 3. my-arsenal-of-aws-security-tools

- **What it is:** Apache-2.0 curated list of open-source AWS security tools
  (defensive, offensive, auditing, DFIR, development security, S3 auditing,
  training).
- **Why useful:** aligns with the existing ecosystem tooling map (Prowler,
  Cloudsplaining, Steampipe) and the simulated-cloud roadmap. Useful as a
  reference taxonomy, not as a bundle of tools to install.
- **Decision:** link-only companion mapping in `docs/AWS-SECURITY-TOOLS-COMPANION.md`;
  future LocalStack-based cloud labs are a separate scoped project.

### 4. OWASP ASVS 4.0

- **What it is:** OWASP Application Security Verification Standard 4.0 (CC BY-SA
  4.0), 14 chapters and 286 requirements across architecture, authentication,
  session, access control, validation, cryptography, logging, data protection,
  communications, malicious code, business logic, files, API, and configuration.
- **Why useful:** gives instructors, lab authors, and reviewers a shared
  requirement vocabulary; V13/V14 map naturally to the API and WAF labs added
  this pass.
- **Implemented:** derived chapter map YAML and Markdown, CC BY-SA notice text,
  backend test that checks chapters, requirement ID format, lab slugs, and
  evidence paths.
- **Caveat:** chapter-level mapping is not certification or full coverage. The
  document states this explicitly.

### 5. OWASP Testing Project archive

- Archived OWASP wiki page (frozen December 2026) describing the older Testing
  Guide v2/v3/v4 project.
- Useful as historical context for test methodology; current OWASP WSTG and
  ASVS supersede it. Kept link-only in the learning-resources register; no
  content copied.

### 6. j00ru/ctf-tasks

- Apache-2.0 archive of low-level CTF challenges (Windows/Linux exploitation,
  reverse engineering) from CONFidence and Dragon CTF 2014-2021.
- Useful only for advanced external practice. OpenCyberRange does not currently
  have a binary-exploitation track, Windows kernel targets, or per-learner VM
  infrastructure to host these safely. Reference-only link; no labs authored.

### 7. How to start RE/malware analysis? (hasherezade)

- Personal blog guide covering isolated lab setup, debuggers/disassemblers,
  sample sources, malware families, and practice exercises.
- No explicit permissive licence on the blog; link-only, do not copy text.
  Added to `docs/LEARNING-RESOURCES.md` as learner reading for Malware and
  Forensics tracks. It complements `malware-1-3-ghidra-static-reversing` and
  `malware-2-1` through `malware-2-3`.

### 8. awesome-pcaptools

- CC0-1.0 list of Linux capture/analysis commands and PCAP-processing tools.
- Useful as a reference when authoring network/PCAP and forensics labs. Not a
  listing target: it covers PCAP tools, not cyber ranges. Reference-only entry
  added to learning resources; core PCAP labs already use Arkime, Wireshark,
  tshark, Scapy, and existing network labs.

### 9. awesome-web-security

- CC0-1.0 curated web security materials and tools list (YAML-generated since
  early 2026).
- High value as an instructor reading/tooling register. Its rubric rewards
  focused resources and penalises category-fit stretch; a broad multi-track
  cyber range is not a clean fit, so if pursued submit via its proposal issue
  form first and ask where it belongs rather than opening a YAML PR unasked.
- Reference-only entry added to learning resources; submission kit note in
  `docs/AWESOME-LIST-SUBMISSIONS.md`.

### 10. awesome-cyber-skills

- CC0-1.0 curated list of hands-on cyber environments (11 domains, 147 labs at
  review time), actively maintained through December 2026.
- Best listing target: contribution guidelines require a free, legal,
  practical environment with a sandbox/scope statement, one-line entry format,
  alphabetical order, and `python scripts/build_contents.py`.
- Also a useful gap benchmark: it lists many vulnerable apps and ranges;
  OpenCyberRange distinguishes itself with 300+ structured, deterministic labs,
  competency mapping, instructor workflows, and a self-hosted Docker Compose
  deployment.
- Reference-only entry and ready-to-paste submission text in
  `docs/AWESOME-LIST-SUBMISSIONS.md`.

### 11. awesome-devsecops

- CC0-1.0, last pushed May 2024. Has Training > Labs and Vulnerable Test Targets
  sections, but states entries must provide Free or Open Source capabilities.
- PolyForm Noncommercial is free for noncommercial use but not OSI open source;
  any submission must state the licence honestly and note the commercial licence
  option. Low priority given staleness and licence friction.

### 12. awesome-osint

- CC-BY-SA-4.0 list of OSINT tools and resources (actively updated December
  2026). Useful as background for OSINT/footprint and social-media labs.
- Added to `docs/OSINT-RESOURCES.md` external indexes as link-only; because it
  is CC BY-SA, derived lists would carry the same licence and notice. No text
  copied.

### 13. wtsxDev/reverse-engineering

- No licence file (all rights reserved); curated list of reverse-engineering
  books, courses, practice targets, hex editors, disassemblers, debuggers, and
  analysis tools; last pushed July 2023.
- Medium usefulness for Malware/Forensics learners who want additional reading
  and practice targets. Link-only entry in learning resources; no text copied.

### 14. analysis-tools-dev/static-analysis

- MIT-licensed curated list of static analysis (SAST), linters, and code-quality
  tools across languages and config formats; actively updated December 2026.
- Useful for `web-11-6-devsecops-pipeline`,
  `software-security-3-4-negative-tests-and-evidence`,
  `platform-3-1-cicd-pipeline-security`, and instructor reading. Reference-only
  in learning resources; potential future input to the ZAP/Nuclei planner
  pattern for a SAST tool-selection companion (not built this pass).

## Cross-cutting policy rules

1. **No licence, no copying.** Repositories without a licence (AD-Attack-Defense,
   wtsxDev/reverse-engineering, hasherezade blog) are link-only.
2. **Copyleft stays separate.** BunkerWeb (AGPL-3.0) is pulled as an unmodified
   container; no code links or vendored source.
3. **Share-alike when derived.** ASVS and awesome-osint derived mappings keep
   CC BY-SA 4.0 notices and licence terms.
4. **Synthetic targets only.** None of these references justifies live third-
   party targets, real cloud credentials, or real directory queries.
5. **Verify live before acting.** Stars, licences, and last-push dates change;
   re-check the repository and licence file when a future session promotes a
   reference-only item into labs or code.
