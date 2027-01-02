# Homelab and external tracks

Status: **companion guidance** for courses that supplement the built-in
OpenCyberRange catalogue with local containers, VMs, or hosted training labs.

The built-in catalogue already covers Wazuh, Suricata, Zeek, Juice Shop, the
Security Onion capstone, and incident triage through deterministic exercises.
This page maps optional self-hosted and external tracks onto those exercises so
learners can go deeper without mixing unmanaged workloads, real data, or real
targets into the teaching deployment.

The track ideas and several safety checks here are adapted from
[`philfunk/cyber-range`](https://github.com/philfunk/cyber-range) (MIT,
Copyright (c) 2026 Philippe Funk). The optional local triage service is in
[`services/soc-copilot/`](../services/soc-copilot/README.md); its upstream
licence is preserved in
[`services/soc-copilot/LICENSE.upstream`](../services/soc-copilot/LICENSE.upstream).

## Safety baseline

Apply these rules before starting any external homelab track:

- Bind management UIs to `127.0.0.1` and keep deliberately vulnerable targets
  on isolated container networks or host-only VM networks.
- Do not mount the Docker socket, run privileged containers, or share the host
  PID/IPC/network namespaces with a lab service.
- Give every container a memory/CPU limit and stop other profiles before
  starting a heavier one.
- Snapshot VMs before a scenario and restore the same clean snapshot between
  scenarios. Do not bridge a vulnerable VM to a home or campus LAN.
- Use only synthetic or purpose-built training data. Do not upload real
  learner records, proprietary APKs, production logs, or live credentials.
- Run one learner-controlled profile at a time unless the host has verified
  capacity, and never leave an unattended exercise exposed beyond loopback.

## Track map

| Track | Optional outside-the-platform route | OpenCyberRange companion | Approximate ceiling |
|---|---|---|---|
| **Wazuh SIEM** | Official single-node Wazuh 4.14.10 containers bound to loopback | `soc-4-1-endpoint-detection-wazuh` | ~9 GiB with the WAF target stack |
| **WAF + Juice Shop** | OWASP ModSecurity CRS in front of a pinned Juice Shop target, or the optional BunkerWeb edge (`docs/BUNKERWEB-WAF.md`) | [`JUICE-SHOP-LABS.md`](JUICE-SHOP-LABS.md), [`API-SECURITY-LABS.md`](API-SECURITY-LABS.md), `web-13-1..3` WAF labs | ~2.5 GiB |
| **Local AI SOC triage** | [`services/soc-copilot`](../services/soc-copilot/README.md) with deterministic fallback and optional local Ollama | `soc-5-1-alert-triage-case-management` | 256 MiB for the copilot; model budget separate |
| **Security Onion** | Official ISO VM; start in Import mode, then Evaluation | `soc-8-1-security-onion-capstone` | 4–6 GiB Import / 10–12 GiB Evaluation |
| **Android static analysis** | Local MobSF container for static APK review | No bundled lab; pair with mobile security concepts | ~3 GiB |
| **Nmap reconnaissance** | On-demand allowlisted scan container with explicit targets | Network track labs | ~512 MiB on demand |
| **PortSwigger Academy** | Official hosted labs with a free Academy account | [`CAREER-AND-CERTIFICATION-RESOURCES.md`](CAREER-AND-CERTIFICATION-RESOURCES.md) | Hosted; no local RAM |
| **GOAD Active Directory** | Official Vagrant/VirtualBox VM provisioner, GOAD-Light recommended | No bundled lab; external VM track | ~20 GiB RAM and ~115 GB disk including snapshots |

## Suggested workflows

### Wazuh and WAF correlation

1. Start the WAF/Juice Shop stack on loopback only and generate a harmless
   request through the proxy.
2. Forward WAF error logs into the Wazuh manager configuration and verify the
   shared log volume is read-only inside the Wazuh stack.
3. Create a synthetic endpoint event (failed login or file-integrity change)
   and correlate it with the WAF event in Threat Hunting.
4. Compare what you saw with the built-in `soc-4-1-endpoint-detection-wazuh`
   evidence requirements.

Keep the local default Wazuh credentials out of shared notes and change them
before any non-local use. Do not expose the stack beyond loopback.

### Local AI SOC triage

Start with the deterministic path: `services/soc-copilot` turns bounded,
synthetic JSONL alerts into advisory reports and clearly marks model failures.
Only after the deterministic workflow is understood, optionally point
`OLLAMA_URL` at a local model. Review the output for unsupported claims and
record the human validation step; the service is not a grading authority.

### Security Onion

Use Import mode first with synthetic PCAP/EVTX files generated inside the lab.
Move to Evaluation only after the second sniffing interface is isolated from
all non-lab networks. Take a clean snapshot before any scenario and shut the
VM down before starting another heavy profile.

### Android static analysis

Run MobSF locally and upload only an APK you built or an official OWASP MAS
Crackme. Review permissions, exported components, network-security
configuration, hardcoded secrets, and signing certificates. Static analysis is
not dynamic instrumentation; a separate isolated emulator/VM is required for
dynamic work. Never upload a proprietary APK to a hosted scanner.

### PortSwigger Academy transfer exercises

Work through the hosted SQL injection, XSS, authentication, and access-control
topics, then reproduce the same class of test against the local Juice Shop
target behind the CRS WAF. Record whether the WAF blocked, logged, or missed the
request, and write a defensive fix or detection for every successful test. Do
not scan hosted Academy labs with local tooling.

### Template-scoped scanning with Nuclei

Use the offline Nuclei scan planner in the Tools panel (`/tools/nuclei-scan/`)
to generate a single-target command from a reviewed template or template path
with conservative limits, no OAST callbacks, and no update checks. Reproduce any
candidate finding by hand and keep reports inside the lab. The planner does not
run Nuclei or fetch templates; see [`NUCLEI-SCAN-PLANNER.md`](NUCLEI-SCAN-PLANNER.md).

### GOAD Active Directory

Use the official GOAD provisioner with host-only networking. GOAD-Light is the
practical choice on a 32 GiB host after stopping other heavy profiles. Verify
snapshots, keep credentials inside the lab, and restore the clean snapshot
between scenarios. Never route vulnerable domain traffic to a production
network.

## Resource policy

The reference homelab uses these approximate configured ceilings; treat them
as planning limits, not steady-state measurements:

| Profile | Approximate ceiling | Notes |
|---|---:|---|
| Core WAF + Juice Shop | 2.5 GiB | Nmap runs on demand |
| Blue team (Wazuh + core) | 9 GiB | Keep other profiles stopped |
| Mobile static analysis (MobSF) | 3 GiB | Static analysis only |
| AI triage (model separate) | 6.5 GiB with local model | Copilot itself is capped at 256 MiB |
| All containers | 19 GiB | Plan for at least 30 GiB physical RAM |
| GOAD-Light VM | ~20 GiB RAM | Roughly 115 GB disk including snapshots |

## Attribution

- Track design and safety guidance adapted from
  [`philfunk/cyber-range`](https://github.com/philfunk/cyber-range), MIT licence,
  Copyright (c) 2026 Philippe Funk.
- Upstream tools and images retain their own licences and terms. Link to their
  official documentation rather than copying source or content into learner
  material.
