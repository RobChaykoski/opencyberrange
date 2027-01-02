# ARTEX detection report: lab coverage and gap closure

This page maps the **ARTEX Detection Report** (AIR-DS-2026-001, *"ARTEX vs
Mizan Chain"*, Renzon Cruz, Agentic Incident Response, 6 December 2026) to the
OpenCyberRange catalogue. Each attack stage in that case study is checked for
two things: an **attack** exercise that lets a learner perform the technique in
a safe environment, and a **defence/detection** exercise that teaches the
controls and telemetry that catch it.

The report is a public reference under CC BY-NC 4.0. The labs listed here are
original scenarios and synthetic targets inspired by the publicly documented
techniques; no report text, real person, or real credential is copied into a
lab.

Status on 23 December 2026, after adding six labs (`web-3-4`, `web-3-5`,
`web-11-12`, `identity-2-2`, `identity-2-3`, `windows-11-10`): 230 labs at that
point; the catalogue now has **319 labs** after the ready-lab pack and the
January 2027 integration labs. Counts are owned by `docs/COUNTS.md` and
`scripts/check-lab-counts.py`.

## Legend

| Status | Meaning |
|---|---|
| **Covered** | An existing lab teaches the attack step and its defensive/detection side |
| **Covered (new)** | Closed in the December 2026 wave; named in bold in the last column |
| **Partial** | The attack or the defensive side exists, but one half is only conceptual or simulated |
| **Gap** | No lab teaches this step; listed under *Remaining gaps* below |

## Coverage matrix

### Reconnaissance

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Portal mapped at machine speed (scripted user agents) | T1595 | `web-1-1` to `web-1-6` web reconnaissance, `web-11-1` API inventory | `network-1-1-port-scan-detection`, `beginning-cybersecurity-2-5-rangebox-log-review`, `beginning-cybersecurity-3-1-rangebox-log-detective`, `linux-5-6-brute-force-detection` | Partial (user-agent detection discussed; no drill) |

### Initial Access

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| SQL injection in tracking page (`ref` UNION SELECT, UPDATE) | T1190 | `web-2-1-basic-sql-injection-get`, `web-2-5-filtered-injection`, `web-3-2-sql-injection-to-shell`, **`web-3-4-postgres-injection-to-rce`** | `linux-5-4-suricata-live-detection` (SQLi rule authoring), **`web-3-4`** (parameterized-query and log-alert remediation, Sigma/KQL rule task) | Covered (new) |
| Upload filter bypassed (`.ASHX` capitalisation) | T1190 | **`web-3-5-webshell-upload-filter-bypass`** | **`web-3-5`** (case-insensitive allowlist, uploads outside web root, detection rule) | Covered (new) |

### Execution

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Commands run through web shell (`w3wp.exe` → `cmd.exe`) | T1059, T1505.003 | `web-2-3-command-injection`, `web-3-3-full-web-to-root`, **`web-3-5`** | **`web-3-5`** (process-spawn and upload-log detection), `linux-5-4-suricata-live-detection` | Covered (new) |
| OS commands through SQL (`COPY ... FROM PROGRAM`) | T1059.004 | **`web-3-4`** | **`web-3-4`** (revoke `pg_execute_server_program`, least-privilege DB role, detection rule) | Covered (new) |
| Commands in pods through anonymous kubelet API | T1610, T1552.001 | **`web-11-12-kubelet-anonymous-api`**, `web-11-8-kubernetes-security` | **`web-11-12`** (disable anonymous auth, Webhook authorization, NetworkPolicy, audit rules) | Covered (new) |
| Scripts as SYSTEM via Azure Run Command | T1059 | **`identity-2-2-managed-identity-to-runcommand`** | **`identity-2-2`** (least-privilege roles, PIM, Activity-log detection queries) | Covered (new) |
| Custom Script Extension rewritten | T1059, T1547 | **`identity-2-2`** | **`identity-2-2`** (extension-write detection, role-scope control) | Covered (new) |
| Poisoned image pushed to registry | T1525, T1195.002 | `web-11-9-supply-chain-integrity`, `web-11-7-container-security`, `web-11-6-devsecops-pipeline` | `web-11-9` (signature/SBOM verification) | Partial (registry write control and detection not hands-on) |

### Persistence

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Web shells left in place | T1505.003 | **`web-3-5`** | **`web-3-5`** (access-log persistence evidence, script-extension detection) | Covered (new) |
| New Entra application created | T1098.001 | **`identity-2-3-entra-app-secrets-pim`** | **`identity-2-3`** (app-governance and creation detection) | Covered (new) |
| Domain Admin password reset | T1098, T1078 | `windows-11-7-dcsync-tickets`, `windows-11-9-ad-capstone` (simulated directory) | `windows-11-8-gpo-laps-defence`, **`windows-11-10`** (Net.EXE command-line detection) | Partial (simulated AD, not live domain) |
| Phantom DLL hijacking of provisioning agent | T1574.001 | — | — | Gap |
| Secrets added to existing application | T1098.001 | **`identity-2-3`** | **`identity-2-3`** (`Add service principal credentials` alert) | Covered (new) |

### Privilege Escalation

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Potato tools (SeImpersonate) tried on web server | T1068 / T1134 | `linux-3-1-suid-privilege-escalation` (Linux analogue only) | — | Gap (Windows privilege escalation) |
| ESC1 certificate for Domain Admin | T1649 | `windows-11-6-adcs-abuse` | `windows-11-6` (template hardening, enrolment approval) | Covered |
| Directory roles and mail read with helpdesk account | T1078.004, T1114.002 | **`identity-2-3`** | **`identity-2-3`** (`MailItemsAccessed` and role-assignment alerts) | Covered (new) |
| Global Administrator granted outside PIM | T1098.003 | **`identity-2-3`** | **`identity-2-3`** (PIM requirement, outside-PIM alert) | Covered (new) |

### Defense Evasion

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Tools renamed after upload | T1036, T1562 | `beginning-cybersecurity-1-7-know-the-file`, `malware-2-1-pe-header-analysis`, **`windows-11-10-host-evasion-detection`** | **`windows-11-10`** (renamed-tool detection and rule task) | Covered (new) |
| Defender exclusions added | T1562.001 | **`windows-11-10`** | **`windows-11-10`** (Defender 5007/1117 alerts, exclusion rule) | Covered (new) |
| Sign-ins with a password from inside the network (ROPC, MFA skipped) | T1078.004 | **`identity-2-3`** | **`identity-2-3`** (block ROPC, Conditional Access, sign-in alert) | Covered (new) |

### Credential Access

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Portal admin login brute-forced | T1110 | `windows-3-3-smb-single-user-brute-force`, `windows-4-5-rdp-brute-force-attack`, `windows-5-4-winrm-credential-brute-force`, `windows-6-4-mssql-credential-brute-force` | `network-1-4-failed-login-analysis`, `linux-5-6-brute-force-detection` | Covered |
| Domain password read from a Kubernetes secret | T1552.001 | **`web-11-12`** | **`web-11-12`** (secret-enumeration detection, RBAC) | Covered (new) |
| Kubernetes secrets read | T1552.001 | **`web-11-12`**, `web-11-8-kubernetes-security` | **`web-11-12`** | Covered (new) |
| Managed identity tokens stolen from instance metadata | T1552.001 | **`identity-2-2`** | **`identity-2-2`** (Key Vault and Activity-log detection) | Covered (new) |
| Key Vault secrets read | T1552.001 | **`identity-2-2`** | **`identity-2-2`** (least-privilege Key Vault access, alerts) | Covered (new) |
| Kerberoast and AS-REP roast | T1558.003, T1558.004 | `windows-11-2-kerberoasting`, `windows-11-3-asrep-spray` | `windows-11-2`, `windows-11-3`, **`windows-11-10`** (4769 burst detection) | Covered |
| Credentials dumped on the domain controller (SAM, LSASS, IFM) | T1003.001, T1003.003 | `windows-11-7-dcsync-tickets`, `forensics-1-1-windows-memory-volatility`, **`windows-11-10`** (telemetry triage) | **`windows-11-10`** (comsvcs, reg save, ntdsutil rules) | Covered (new) |
| Logon as Domain Admin with the ESC1 certificate (PKINIT) | T1649, T1550 | `windows-11-6-adcs-abuse`, `windows-11-7-dcsync-tickets` | `windows-11-6`, `windows-11-7` | Partial (simulated directory) |
| DCSync | T1003.006 | `windows-11-7-dcsync-tickets` | `windows-11-7`, **`windows-11-10`** (4662 replication-rights detection) | Covered |
| Workstation secrets taken (DPAPI, hives, Mimikatz) | T1003, T1555 | `forensics-1-1-windows-memory-volatility`, **`windows-11-10`** (loot telemetry) | **`windows-11-10`** (LSASS and hive-dump detection) | Partial (detection covered; no hands-on DPAPI extraction lab) |
| Password guessing against Microsoft 365 | T1110.003 | `windows-11-3-asrep-spray` (on-prem analogue), **`identity-2-3`** (password grant) | `network-1-4-failed-login-analysis`, **`identity-2-3`** (sign-in 50053 detection) | Partial (cloud spray not hands-on) |
| Deployment password in Group Policy files (`cpassword`) | T1552.006 | `windows-11-8-gpo-laps-defence` | `windows-11-8`, **`windows-11-10`** (SYSVOL search detection) | Covered |
| Contractor cluster-admin kubeconfig taken | T1552.001, T1537 | `web-11-8-kubernetes-security`, **`web-11-12`** (deployer token and kubeconfig concept) | **`web-11-12`** (secret-read and kubeconfig access detection) | Partial (etcd backup path conceptual) |

### Discovery

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| AD enumerated over LDAPS | T1087.002 | `windows-11-1-ad-domain-enumeration`, `windows-7-1` to `windows-7-6` | `windows-11-1` (directory-search alerting), `windows-11-9` | Covered |
| Internal network scanned | T1046 | `linux-1-1` to `linux-1-8`, `windows-1-1` to `windows-1-5`, `network-1-1-packet-capture-analysis` | `network-1-1-port-scan-detection`, `linux-5-4-suricata-live-detection` | Covered |

### Lateral Movement

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Admin shares mapped with harvested password | T1021.002 | `windows-2-1` to `windows-2-10`, `windows-8-1` to `windows-8-5` | **`windows-11-10`** (`net use` admin-share detection) | Covered (new) |
| Pass-the-hash and pass-the-ticket | T1550.002, T1550.003 | `windows-11-7-dcsync-tickets`, `windows-11-5-delegation-abuse` | `windows-11-7`, **`windows-11-10`** (ticket anomaly detection) | Partial (simulated) |
| PowerShell remoting to the domain controller | T1021.006 | `windows-5-5-winrm-command-execution`, `windows-5-6-winrm-file-retrieval` | **`windows-11-10`** (`winrs` detection), `windows-5-*` hardening | Covered |

### Collection

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| File server loot collected | T1005, T1560 | `linux-4-2-post-exploitation-data-harvest`, **`windows-11-10`** (staging/loot telemetry) | **`windows-11-10`**, `network-2-4-dns-exfiltration` | Partial (no live file-server exfil exercise) |
| Mailboxes and SharePoint read | T1114.002 | **`identity-2-3`** (executive mailbox read) | **`identity-2-3`** (`MailItemsAccessed` alert) | Partial (mail covered; SharePoint not covered) |

### Exfiltration

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Customer database downloaded from an open folder | T1213, T1048 | `web-11-11-zap-baseline-triage` (exposed export directory), `linux-4-2` | `web-11-11`, `network-1-1-port-scan-detection` | Partial (no full backup-download exercise) |
| Backup storage downloaded with SAS token | T1530 | — | — | Gap |
| Data downloaded through the web shell | T1041, T1071 | **`web-3-5`** (handler file reads), `network-2-5-attack-chain-analysis` | **`web-3-5`**, `network-2-5` | Covered (new) |
| Secrets carried out in Run Command output | T1048 | **`identity-2-2`** | **`identity-2-2`** | Covered (new) |
| Company data copied to a staging folder on web server | T1074.001 | `linux-4-2-post-exploitation-data-harvest`, **`windows-11-10`** | **`windows-11-10`** | Covered (new) |

### Impact

| ARTEX step | ATT&CK | Attack coverage | Defence / detection coverage | Status |
|---|---|---|---|---|
| Bank keys dumped to pod logs | T1552, T1005 | **`web-11-12`** (settlement pod log exposure) | **`web-11-12`** (keep secrets out of logs, pod-log access alerts) | Covered (new) |

## Cross-cutting detection engineering

| ARTEX detection source | Where it is taught | Status |
|---|---|---|
| Sigma rules | `linux-5-4-suricata-live-detection` (rule authoring mindset); `malware-2-3-yara-incident-triage` (rule authoring with false-positive notes); every new lab asks the learner to write Sigma or KQL rules with false-positive notes | Partial: learners write rules in reports, not yet executed in an interactive rule engine |
| Splunk SPL / Defender XQL / Sentinel KQL | `network-1-2-log-correlation`, `network-1-4-failed-login-analysis`, `linux-5-6-brute-force-detection` (log analysis, not vendor query languages) | Gap: vendor query language lab not yet built |
| Detection pathway (planned DET-01 to DET-08 modules and synthetic datasets in `platform/backend/app/data/detection-pathway.yaml`) | Dataset and pathway spec exist; planned labs `detection-1-1` through `detection-3-2` are not implemented | Planned |

## New labs added in this wave

| Lab | Track | Attack coverage | Defence / detection taught |
|---|---|---|---|
| `web-3-4-postgres-injection-to-rce` | Web | Tracking-page SQLi, boolean and UNION injection, stacked `COPY ... FROM PROGRAM` command execution, output retrieval | Parameterized queries, least-privilege database role, egress restriction, SQLi and `COPY FROM PROGRAM` detection rules |
| `web-3-5-webshell-upload-filter-bypass` | Web | Case-sensitive upload filter bypass (`.ASHX`), web shell command execution, persistence | Case-insensitive allowlist, storage outside web root, script-execution controls, upload and process-spawn detection |
| `web-11-12-kubelet-anonymous-api` | Web | Anonymous kubelet `/pods` and `/run`, service-account token theft, Kubernetes secret and pod-log exposure | Disable anonymous auth, Webhook authorization, NetworkPolicy, narrow RBAC, audit detection |
| `identity-2-2-managed-identity-to-runcommand` | Identity | Metadata token request, Key Vault secret read, OAuth client-credentials exchange, Run Command as SYSTEM, extension rewrite | Least-privilege identity and role scope, PIM, Key Vault and Activity-log detection queries |
| `identity-2-3-entra-app-secrets-pim` | Identity | Leaked helpdesk credential, ROPC sign-in, app creation and secret addition, Global Administrator outside PIM, mailbox read | Block ROPC, require MFA, enforce PIM, restrict app credentials, sign-in and audit detection |
| `windows-11-10-host-evasion-detection` | Windows | Telemetry triage of renamed tools, Defender exclusions, LSASS/hive dumps, NTDS IFM, Kerberoasting, DCSync, admin shares, WinRM, SYSVOL cpassword search | Endpoint and identity controls plus Sigma/KQL rule authoring with false-positive notes |

Each new lab records its attack steps and defensive tasks in `lab.yaml`
(`learning_outcomes`, `assessment_criteria`, `defensive_skills`,
`report_questions`, `analyst_finding_required: true`) and in a companion
workbook page. The automated solve steps prove the attack path; the
analyst-finding requirement carries the defence/detection work into grading.

## Remaining gaps

These ARTEX steps are still not hands-on in the catalogue and are the next
candidates for authoring:

1. **Windows privilege escalation (potato / SeImpersonate)** — add a Windows
   privesc lab (token impersonation or service permission abuse) with the
   detection side.
2. **Phantom DLL search-order hijacking** — add a persistence lab around an
   unprotected application directory and a writable DLL search path, with
   signature and directory-permission controls.
3. **Cloud storage SAS/backup download** — add a storage-account lab covering
   over-broad SAS tokens, least-privilege read access, and download logging.
4. **SharePoint and OneDrive collection** — extend the Microsoft 365 lab
   surface beyond mailbox read.
5. **Registry poisoning** — add a hands-on unsigned registry push and digest
   pinning/admission-control exercise built on `web-11-9`.
6. **Interactive Sigma/KQL execution** — implement the planned detection
   pathway labs (`detection-1-1` through `detection-3-2`) and the vendor-query
   language lab so rule authoring is executed and graded, not just written in
   the report.
7. **Live Active Directory path** — the `windows-11-*` labs simulate directory
   artifacts; a live AD domain would make PKINIT, pass-the-ticket, and password
   reset steps fully hands-on. This is a platform/environment change, not a
   metadata-only lab.

## Maintenance rule

When a new lab or detection exercise is added, update the matching row in this
matrix, run `python scripts/check-lab-counts.py --check`, `python
scripts/lint_labs.py --check`, and `python scripts/documentation_map.py
--check`. Do not copy ARTEX case data (hostnames, users, tokens, hashes) into a
lab; author only synthetic equivalents.
