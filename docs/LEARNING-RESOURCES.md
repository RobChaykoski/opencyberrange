# Learning resources

Status: **external reading register.** Nothing here is vendored, copied, or
required to complete a lab. These are resources an instructor can point a
learner at when a lab leaves a gap, and a learner can read on their own time.

The platform teaches with deterministic, offline evidence. An external guide is
background reading around a lab; it is never the assessed path.

## Licence position

| Source | Licence | Handling |
|---|---|---|
| [The Missing Manual](https://themissingmanual.dev/) | **Not declared.** The project publishes no licence file and GitHub reports `NOASSERTION`, so treat it as all rights reserved | Link only. Do not copy guide text into the Workbook, a lab, or a quiz bank |
| [Quizbun](https://quizbun.fyi/) | MIT (site and quiz tooling, `a-dev/quizbun`) | Link only. The MIT notice would have to travel if questions were ever vendored, so a link keeps attribution exact |
| [Centri](https://www.centri.org/) free courses, including [Mental Health in Cybersecurity](https://www.centri.org/courses/mental-health-in-cybersecurity) | Proprietary provider content; free with provider account | Link only. Requires a Centri account; certificate terms and eligibility are provider-controlled |
| [PortSwigger Web Security Academy labs](https://portswigger.net/web-security/all-labs) | Proprietary provider content; free practice labs | Link only. Authorised provider-hosted targets only; never point techniques at OpenCyberRange or third-party systems |
| [CyberStart Canada](https://cybersecurecatalyst.ca/cyberstart/) | Proprietary program page; free program with eligibility rules | Link only. Verify current age, region, and availability with Rogers Cybersecure Catalyst |
| [Great Learning Academy free cybersecurity courses](https://www.mygreatlearning.com/cybersecurity/free-courses) | Proprietary provider content; free with provider account | Link only. Free courses may issue a provider certificate of completion; verify current terms |
| [Dark Reading Resource Library](https://www.darkreading.com/resources) | Vendor-sponsored and gated content | Link only; background and current-awareness reading, not assessed content |
| [How to start RE/malware analysis?](https://hshrzd.wordpress.com/how-to-start/) | No explicit licence on the personal blog | Link only. Do not copy blog text into the Workbook, a lab, or a quiz bank |
| [j00ru/ctf-tasks](https://github.com/j00ru/ctf-tasks) | Apache-2.0 | Link only; advanced external binary/kernel exploitation practice, not hosted or assessed by OpenCyberRange |
| [awesome-pcaptools](https://github.com/caesar0301/awesome-pcaptools) | CC0-1.0 | Link only; PCAP/network traffic tooling reference for lab authors |
| [awesome-web-security](https://github.com/qazbnm456/awesome-web-security) | CC0-1.0 (per repository README) | Link only; web-security reading and tooling reference |
| [awesome-cyber-skills](https://github.com/joe-shenouda/awesome-cyber-skills) | CC0-1.0 | Link only; hands-on environment index and gap benchmark |
| [awesome-devsecops](https://github.com/devsecops/awesome-devsecops) | CC0-1.0 | Link only; DevSecOps reading/tooling index; note free/open-source wording when submitting |
| [awesome-osint](https://github.com/jivoi/awesome-osint) | CC-BY-SA-4.0 | Link only in the OSINT external index; derived lists would keep the share-alike notice |
| [wtsxDev/reverse-engineering](https://github.com/wtsxDev/reverse-engineering) | No licence declared - all rights reserved | Link only. Do not copy its list or descriptions |
| [analysis-tools-dev/static-analysis](https://github.com/analysis-tools-dev/static-analysis) | MIT | Link only; SAST/linter tooling reference for DevSecOps and Software Security reading |
| [OWASP ASVS 4.0](https://github.com/OWASP/ASVS/tree/master/4.0) | CC-BY-SA-4.0 | Derived chapter map keeps the CC BY-SA 4.0 notice; see [OWASP ASVS 4.0 lab map](OWASP-ASVS-4.0-LAB-MAP.md) |
| [OWASP Testing Project archive](https://archive.owasp.org/index.php/OWASP_Testing_Project) | Archived OWASP wiki content; reference only | Link only; historical methodology, superseded by WSTG and ASVS |

If either source changes its licence, or if a guide is ever quoted at length,
record it in `platform/backend/app/data/external-datasets.yaml` first, as the
[OSINT resources](OSINT-RESOURCES.md) register does for its tools.

## The Missing Manual

Free, text-first explanations written for people who can read but have not been
told the underlying model yet. Two categories line up with the catalogue.

### Networking (9 guides)

| Guide | Level | Where it fits |
|---|---|---|
| How the Internet Actually Works | beginner | `network-0-1`, `beginning-cybersecurity-1-*` |
| IP Addresses, DNS & Ports, Explained | beginner | `network-0-2-dns-basics`, any lab whose first step is "find the target" |
| HTTP, Explained | beginner | `web-1-1` to `web-1-4`; the request/response page in `CH_WEB01` |
| Your Home Network, Explained | beginner | Beginning Cybersecurity context; NAT and the home router |
| The TCP/IP Model Without the Acronym Soup | intermediate | `network-12-*` topology labs |
| Troubleshooting Networks | intermediate | the "target unreachable" step in every network lab |
| Designing an Enterprise Network | advanced | `network-12-*`; segmentation and blast radius |
| What a VPN Actually Does | beginner | WireGuard and RangeBox transport material |
| Email, Demystified (SPF, DKIM, DMARC) | intermediate | the email and phishing exercises; SPF/DKIM checks |

### Security (12 guides)

| Guide | Level | Where it fits |
|---|---|---|
| What "Security" Even Means (threat modeling) | beginner | first week; the four questions behind every lab brief |
| How Passwords Should Be Stored (hashing) | beginner | `linux-*` credential labs; the platform's own Argon2id choice |
| CORS, Explained | beginner | `web-11-1`, `web-11-2` API labs |
| Auth vs Authz (sessions, JWT, OAuth) | intermediate | `web-11-4-jwt-security`, `web-11-5-oauth-abuse` |
| HTTPS / TLS, Explained | intermediate | `web-1-4-header-analysis`; certificate inspection |
| SQL Injection & XSS, Explained | intermediate | `web-2-*`, `web-3-*` |
| The OWASP Top 10, Explained | intermediate | the web track overview; a shared vocabulary for findings |
| Secrets Management | intermediate | `web-11-6-devsecops-pipeline` |
| Supply-Chain Security | intermediate | `web-11-9-supply-chain-integrity`; also this repository's own lock and pin gates |
| Security Headers: CSP, HSTS, and Friends | intermediate | `web-1-4`; the platform's own nginx policy is a worked example |
| Two-Factor Authentication, Explained | beginner | `beginning-cybersecurity-2-4-mfa-lost-phone` |
| Threat Modeling a Real System | advanced | capstones; STRIDE against a system rather than a bug |

## Quizbun

Short, self-marking quizzes with explanations. Both are MIT-licensed; both are
worth assigning as a warm-up or a wrap-up, not as an assessment.

| Quiz | Questions | Why it earns a slot |
|---|---|---|
| [Copyright & licenses for people who ship code](https://quizbun.fyi/quizzes/copyright-and-licenses-for-people-who-ship-code/) | 51 | MIT's one condition, Apache-2.0's patent grant, what actually triggers AGPL §13, why "no licence" means all rights reserved, SPDX expressions, DCO vs CLA. It is the best short treatment of the rules this repository is itself subject to: PolyForm licence, GPL tools kept reference-only, bundled notices surviving a build. Fits `SWSEC01` and instructor onboarding |
| [Hollywood hacking: real or nonsense?](https://quizbun.fyi/quizzes/hollywood-hacking-real-or-nonsense/) | 14 | `nmap -sS`, the SSH default port, why `10.2.2.2` implies where the attacker sits, the real SSH1 CRC32 bug, and why "Enhance!" cannot invent detail. A low-stakes way to make `network-0-*` and `windows-1-2` feel concrete |

## Reverse engineering, low-level practice, and curated indexes

Additional reading for learners and lab authors. None of these is an assessed
path, and none is vendored.

| Resource | Where it fits | Note |
|---|---|---|
| [How to start RE/malware analysis?](https://hshrzd.wordpress.com/how-to-start/) | Malware and Forensics tracks; `malware-1-3-ghidra-static-reversing` and the YARA/PE labs | Isolated-VM setup, debugger/disassembler learning, sample-handling cautions. Link only; no explicit blog licence |
| [wtsxDev/reverse-engineering](https://github.com/wtsxDev/reverse-engineering) | Malware/Forensics learners wanting books, courses, and tool lists | Link only; no licence declared |
| [j00ru/ctf-tasks](https://github.com/j00ru/ctf-tasks) | Advanced external practice in Windows/Linux exploitation and reverse engineering | Apache-2.0; not hosted, no pwn track or kernel lab environment today |
| [awesome-pcaptools](https://github.com/caesar0301/awesome-pcaptools) | Network analysis, packet capture, and forensics lab authoring | CC0-1.0; PCAP tooling index |
| [analysis-tools-dev/static-analysis](https://github.com/analysis-tools-dev/static-analysis) | DevSecOps, Software Security, and Platform Engineering reading; SAST/linter selection | MIT; complements `web-11-6-devsecops-pipeline` and `software-security-3-4-negative-tests-and-evidence` |
| [awesome-cyber-skills](https://github.com/joe-shenouda/awesome-cyber-skills) | Hands-on environment discovery and competitive/gap review | CC0-1.0; OpenCyberRange listing submission kit is in [Awesome-list submissions](AWESOME-LIST-SUBMISSIONS.md) |
| [awesome-web-security](https://github.com/qazbnm456/awesome-web-security) | Web-security reading and tooling discovery | CC0-1.0; current README is generated from YAML entries |
| [awesome-devsecops](https://github.com/devsecops/awesome-devsecops) | DevSecOps tools and training index | CC0-1.0; last pushed May 2024; free/open-source wording needs licence care |
| [awesome-osint](https://github.com/jivoi/awesome-osint) | OSINT tooling and footprinting background; see [OSINT resources](OSINT-RESOURCES.md) | CC-BY-SA-4.0; link only |
| [OWASP Testing Project archive](https://archive.owasp.org/index.php/OWASP_Testing_Project) | Historical web-testing methodology background | Use current OWASP WSTG/ASVS and [ASVS lab map](OWASP-ASVS-4.0-LAB-MAP.md) for current mapping |

## Opportunities and further learning (Career Atlas)

The machine-readable register is
`platform/backend/app/data/learning-opportunities.yaml` (reviewed
**2026-12-21**). It maps external opportunities to Career Atlas families,
canonical track slugs, competency taxonomy ids, and Beginning Cybersecurity
starter-lab topics. The same records power the **Further learning & outside
credentials** panel on the Career GPS tab and the opportunities shown in each
Career Atlas family detail.

Learners can record self-reported external credentials against a curated
opportunity or a custom subject. The record maps through the same register and
acts as a bounded supporting signal in Career GPS and Career Atlas. It is always
labelled **self-reported** and is never treated as verified platform evidence,
a held competency, or a hiring signal.

| Subject | Example opportunities | Related Career Atlas families |
|---|---|---|
| Wellbeing and sustainable security work | Centri: Mental Health in Cybersecurity (stress, burnout, imposter syndrome, alert fatigue) | Defensive / SOC; Leadership / Education |
| Cybersecurity foundations | CyberStart Canada; Great Learning: Introduction to Cyber Security; Centri free courses | Defensive / SOC; Application Security |
| Network analysis | Centri: Introduction to Network Analysis; Great Learning: Network Security | Defensive / SOC; Threat Intelligence / OSINT |
| OSINT and online research | Centri: Introduction to OSINT; Great Learning: Introduction to Information Security | Threat Intelligence / OSINT; DFIR / Investigation |
| Digital forensics | Centri: Introduction to Digital Forensics; Great Learning: Cyber Forensics | DFIR / Investigation; Defensive / SOC |
| Threat hunting and detection | Centri: Introduction to Threat Hunting; Great Learning: Advanced Cyber Security – Threats and Governance | Defensive / SOC; Threat Intelligence / OSINT |
| Web application security | PortSwigger Web Security Academy labs | Application Security; Offensive Security |
| Linux, Windows, scripting, virtual machines | Centri Introduction to Bash, PowerShell, Python, and Virtual Machines | Builder/AppSec; Defensive / SOC; Offensive Security |
| Governance, risk, and cloud foundations | Great Learning ISO 27001 Essentials and free catalogue; Dark Reading Resource Library | Governance, Risk & Compliance; Leadership; Cloud Security |
| Career navigation | SWOCTS Resources; Security Certification Roadmap; CISO MindMap 2026 | Leadership / Education; Governance, Risk & Compliance |

### Beginning Cybersecurity starter-lab references

The register carries proposed, **reference-only** starter-lab ideas for
Beginning Cybersecurity. They are inputs for authoring new content; they are not
authored labs and do not affect progress or assessment.

| Proposed starter idea | Reference opportunities | Focus |
|---|---|---|
| Shift check-in: spotting alert fatigue | Centri: Mental Health in Cybersecurity | Wellbeing, alert fatigue, escalation |
| Your first safe lab: what is cybersecurity? | CyberStart Canada; Great Learning: Introduction to Cyber Security; Centri free catalogue | Foundations, safe habits, career exploration |
| Read one web request | PortSwigger Web Security Academy labs; Centri: Introduction to Network Analysis | HTTP request/response, web fundamentals |
| Packet trace detective | Centri: Introduction to Network Analysis; Great Learning: Network Security | DNS/HTTP evidence, packet analysis |
| Verify a claim with two sources | Centri: Introduction to OSINT; Great Learning: Introduction to Information Security | Source verification, OSINT ethics |
| Before you change anything: snapshots and safe practice | Centri: Introduction to Virtual Machines; CyberStart Canada | Virtual machines, safe practice, evidence |

When an idea becomes a real lab, author synthetic data only, map it to the
reviewed competency contract, follow the `analyst_finding_required` rollout
policy, and run the lab validation and QA gates.

## Rules for using an external resource

- Link, do not copy. Neither source is vendored, and one of them declares no
  licence at all.
- Never make an external quiz or guide the assessed path. Completion and
  evidence come from the lab, not the reading. A self-reported outside
  credential is a supporting signal only and never replaces lab evidence.
- Verify provider eligibility, cost, and certificate terms at each review.
  Do not copy provider course text, questions, branding, or certificates.
- Prefer a guide that explains a model over one that lists commands; the labs
  already supply the commands.
- Re-check the licence before quoting more than a sentence.
