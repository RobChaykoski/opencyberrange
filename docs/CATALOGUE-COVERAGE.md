# Catalogue coverage against critical infrastructure

What the 312 labs cover, expressed in the language a critical-infrastructure
training buyer already uses: the ten sectors and the NIST Cybersecurity
Framework functions. Counts come from the lab manifests in `platform/labs/`
(verified 28 December 2026; `docs/COUNTS.md` is the count index); the sector
mapping is editorial, based on each track's briefs, not a certification.

Related: [Why RangeBox exists](WHY-RANGEBOX.md),
[Pilot 2 instructor pack](PILOT-2-INSTRUCTOR-PACK.md),
[OpenGRC evidence examples](OPENGRC-EVIDENCE-EXAMPLES.md).

## By track

| Track | Labs | What it builds | Sectors it fits | CSF 2.0 |
|---|---:|---|---|---|
| Windows | 65 | Active Directory, endpoint, identity abuse and defence | All, especially government, finance, health | Protect, Detect, Respond |
| Linux | 37 | Server hardening, services, privilege, host forensics | ICT, energy, water, manufacturing | Protect, Detect |
| Web | 41 | Public-facing application exploitation, API security, and fixes | Finance, health, government, ICT | Identify, Protect |
| Network | 26 | Segmentation, traffic analysis, DNS/email integrity, protocol abuse | ICT and every sector with an IT/OT boundary | Detect, Respond |
| Beginning Cybersecurity | 18 | Onboarding, safe failure, first evidence | All | Govern, Identify |
| Malware | 10 | Analysis, containment, indicators | All | Detect, Respond |
| OSINT | 10 | Exposure, attribution, open-source collection | Government, finance, research | Identify |
| Metasploit | 8 | Adversary emulation and control validation | All | Identify, Protect |
| Software Security | 6 | Secure design, supply chain, CI/CD | Manufacturing, ICT | Identify, Protect |
| AI | 15 | LLM, agentic-skill, and AI-system security | ICT and any sector adopting AI | Identify, Govern |
| Forensics | 5 | Incident reconstruction and evidence | All | Respond, Recover |
| OT | 5 | ICS/SCADA concepts and defence | Energy, water, manufacturing, transport | Protect, Detect |
| Identity | 14 | Session, MFA, federation, and access-control design | Finance, government, health | Protect |
| Vulnerability Management | 8 | Asset inventory, authenticated scanning, risk scoring, remediation | All | Identify, Protect |
| Security Operations | 8 | Telemetry, SIEM, detection-as-code, triage, and case management | All | Detect, Respond |
| Platform Engineering | 9 | Containers, Kubernetes, CI/CD, infrastructure as code, service mesh | ICT, manufacturing | Identify, Protect |
| Network Engineering | 9 | Source of truth, monitoring, configuration backup, segmentation, NAC | ICT, energy, government | Identify, Protect |
| Detection Engineering | 7 | Sigma/KQL hunting, Windows/Sysmon/Zeek/Suricata evidence | All | Detect, Respond |
| Cyber-Physical | 3 | Navigation, industrial safety, and space-link command trust | Transport, energy, telecom | Identify, Protect, Detect |
| Space / Non-Terrestrial | 8 | Satellite bus telemetry, TT&C replay, NTN access, mission resilience | Telecom, government, research | Identify, Protect, Detect |

## By sector

Depth is judged by how many labs speak to the sector's actual systems, not how
many labs a learner could repurpose.

| Sector | Depth | What is there | What is missing |
|---|---|---|---|
| Information and communications technology | Strong | Windows, Linux, network, web, identity, AI | Telecom-specific signalling and BGP scenarios |
| Government | Moderate | Identity, OSINT, forensics, Windows | Election and public-service continuity scenarios |
| Finance | Moderate | Web, identity, OSINT, forensics | Payment flows, fraud analytics, third-party risk |
| Energy and utilities | Thin | OT concepts, network, Linux | Grid protocols, historian, substation remote access |
| Water | Thin | OT concepts, network | Pump station, telemetry, remote-access misuse |
| Health | Thin | Web, identity, forensics | Clinical applications, medical-device networks |
| Transportation | Thin | Network, OT concepts | Rail, aviation, maritime, vehicle networks |
| Manufacturing | Thin | OT concepts, software security | Production-line control, supplier access |
| Food | Thin | Generic IT only | Cold chain, distribution, supplier integrity |
| Safety | Thin | Generic IT only | Emergency-services communications and dispatch |

## The honest gap

The catalogue is deep where most cyber training is deep — enterprise IT,
Windows, web, and Linux — and thin exactly where the national conversation is.
Five OT labs is a credible introduction, not a critical-infrastructure
programme. A buyer from a utility or a water authority will notice that in the
first meeting.

That is a content investment, not an architecture problem. The platform,
isolation model, and evidence chain already fit; the scenarios do not.

## Twelve labs that would change the conversation

| # | Sector | Lab | Why it matters |
|---:|---|---|---|
| 1 | Energy | Modbus/PLC read and write | The protocol most grids actually expose |
| 2 | Energy | Historian and HMI exposure | Where OT data and operators meet IT |
| 3 | Energy | IT/OT segmentation failure | The most common real incident pattern |
| 4 | Water | Pump-station telemetry abuse | Small utilities are the softest target |
| 5 | Water | Remote-access appliance compromise | Vendors, VPNs, and shared credentials |
| 6 | Health | Clinical web application | Patient-facing systems with weak change control |
| 7 | Health | Medical-device network discovery | Asset visibility before defence |
| 8 | Finance | Card-payment flow tampering | The sector's core transaction path |
| 9 | Finance | Third-party and supplier risk | The breach usually arrives through a vendor |
| 10 | Telecom | DNS and BGP resilience | Salt Typhoon-class infrastructure targeting |
| 11 | Manufacturing | CI/CD pipeline compromise | Software supply chain reaching the factory floor |
| 12 | All | Influence-operation detection | OSINT track extension for disinformation |

## How to use this in a pilot conversation

1. Open with the sector table, not the feature list: "here is your sector's
   depth and here is the gap".
2. Offer the twelve labs as a scoped content sprint, priced separately from the
   platform.
3. Put the evidence chain behind it: the same lab produces a rubric review and an
   aggregate bundle OpenGRC can accept. See
   [OpenGRC evidence integration examples](OPENGRC-EVIDENCE-EXAMPLES.md).
4. Do not claim compliance. Claim capability, with evidence, and let the
   institution map it to its own controls.

## Keeping this page honest

- Recount from the manifests when labs are added; do not edit the numbers by hand.
- A track moving sector is a content decision; record it in the commit message.
- If a sector row says "thin", the next lab for that sector is worth more than
  another enterprise-IT lab.
