# 2027 tracks — Security Operations, Platform Engineering, Network Engineering

Source contract: `docs/CURRICULUM-TRACKS-2027.md`. One flagship CTF-format lab
per planned chapter (`SOC01`–`SOC08`, `PLAT01`–`PLAT09`, `NENG01`–`NENG09`).
Track slugs are the manifest ids `soc`, `platform`, `neteng`. All targets are
local containers or synthetic simulators; no live cloud account, production
scanner, or vendor licence is required. Heavy tools (Security Onion, Cilium,
Calico, Istio, Keycloak, OpenIAM) are represented by deterministic simulators
for the CTF evidence layer; a full container profile can replace a simulator
later without changing the content.

## Security Operations (`soc`)

### `soc-1-1-telemetry-foundations`

**Title:** Telemetry Foundations · **Track/Level:** soc / 1 · **Difficulty:** beginner · **Minutes:** 60 · **Points:** 200 · **Prerequisites:** none
**Flag:** `OCR{baseline_sensor_gap_and_clock_skew}`
**Scenario:** A small SOC has telemetry from endpoint, network, and cloud sources with one host missing Sysmon and one source sending timestamps 15 minutes in the future. Build a telemetry inventory, find the gaps, and write the collection requirement.
**Objective:** Inventory telemetry sources, identify coverage and clock gaps, and align collection with minimum-necessary data.
**Environment:** `soc-sim:8080` (`/sources`, `/events/summary`, `/health`); synthetic docs only.
**Tasks:** (1) List sources, coverage, and expected fields; (2) Detect missing source and clock skew; (3) Prioritise the gap to close; (4) Write a collection requirement with privacy note.
**Hints:** (5m) Inventory by asset, not by tool; (20m) Compare clock offset field to reference; (40m) Minimum necessary means no keystrokes or history.
**Test steps:** `curl -fsS http://{target.soc_sim}:8080/sources` returns sources; Python finds missing coverage and skew → `gaps_detected`; POST gap summary → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Telemetry Foundations": source/coverage matrix; clock sync check; 3-question quiz.
**Instructor key:** Missing Sysmon on `fs02`, `cloud-audit` +15 min skew. Fix: deploy agent, NTP check, collection policy.
**Alignment:** competencies `SOC-001`, `NET-026`, `SIEM-001`, `PROF-001`; NICE `PD-WRL-001`, `PD-WRL-003`, `IO-WRL-004`; ATT&CK `T1562.006`, `T1070`.
**Defensive takeaway:** Detection depends on telemetry you actually receive, on time, from the right assets.

### `soc-2-1-network-detection-suricata`

**Title:** Network Detection with Suricata · **Track/Level:** soc / 2 · **Difficulty:** beginner · **Minutes:** 75 · **Points:** 250 · **Prerequisites:** `soc-1-1-telemetry-foundations`
**Flag:** `OCR{suricata_rule_catches_c2_beacon_with_benign_noise}`
**Scenario:** Use a synthetic Suricata rule and capture to distinguish a periodic C2 beacon from normal scheduled updates, write a rule, and record a disposition.
**Objective:** Write a targeted Suricata rule with a benign near-match test and triage an alert.
**Environment:** `soc-sim:8080` (`/suricata/rules`, `/suricata/eve`, `/datasets/zeek-http.jsonl`).
**Tasks:** (1) Baseline beacon interval and user agent; (2) Write a rule matching the beacon and not the benign update; (3) Explain false positives; (4) Record disposition and severity.
**Hints:** (10m) Periodicity matters more than a single request; (30m) Use a benign update to test; (55m) A rule that matches every POST is noise.
**Test steps:** `curl -fsS http://{target.soc_sim}:8080/suricata/eve` returns alerts; Python checks rule contains `content`/`pcre` + `sid` → `rule_valid`; positive fixture matches, benign does not → `tuned`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Network Detection with Suricata": rule anatomy; false-positive note; 3-question quiz.
**Instructor key:** Beacon has fixed 60s interval and static URI; rule `flow:established,to_server; content:"/sync/v2"; ...` with threshold; benign update has different UA.
**Alignment:** competencies `SOC-001`, `NET-031`, `TH-008`, `SIEM-006`; NICE `PD-WRL-001`, `DD-WRL-003`, `IO-WRL-004`; ATT&CK `T1071.001`, `T1568`.
**Defensive takeaway:** Network detections need behavioural thresholds and benign tests; an analyst must still confirm with context.

### `soc-3-1-network-metadata-zeek`

**Title:** Network Metadata and Hunting with Zeek · **Track/Level:** soc / 3 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `soc-2-1-network-detection-suricata`
**Flag:** `OCR{zeek_uid_links_long_dns_tunnel_to_http_exfil}`
**Scenario:** Using Zeek conn/DNS/HTTP logs, find the DNS tunnel, join it to the HTTP session by IP and timing, and name the host that originated it.
**Objective:** Hunt through metadata, build a session chain, and document evidence with Zeek UIDs.
**Environment:** `soc-sim:8080` serves Zeek datasets and a join helper endpoint `/hunt/check`.
**Tasks:** (1) Find long-label DNS queries; (2) Join to HTTP POST by IP/time; (3) Identify source host from Sysmon fixture; (4) Write a hunt note citing UIDs.
**Hints:** (10m) Query length distribution; (35m) Join on IP, not on hostname; (65m) Cite original UIDs so the result is reproducible.
**Test steps:** `curl -fsS http://{target.soc_sim}:8080/datasets/zeek-dns.jsonl` returns lines; Python prints long-label query → `tunnel_query`; join fixture validates http UID → `linked`; POST tuple → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Network Metadata and Hunting": Zeek UID map; evidence note; 3-question quiz.
**Instructor key:** `10.20.3.44` queries long TXT label then POSTs base32 payload; cite DNS UID and HTTP UID.
**Alignment:** competencies `NET-035`, `NET-029`, `NET-030`, `TH-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `PD-WRL-004`; ATT&CK `T1071.004`, `T1048.003`, `T1041`.
**Defensive takeaway:** Network metadata is durable evidence; join UIDs and times to tell the story.

### `soc-4-1-endpoint-detection-wazuh`

**Title:** Endpoint and Vulnerability Detection with Wazuh · **Track/Level:** soc / 4 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `soc-1-1-telemetry-foundations`
**Flag:** `OCR{wazuh_rule_fires_on_fim_change_and_vuln_match}`
**Scenario:** A simulated Wazuh manager receives File Integrity Monitoring and vulnerability-detector events for a synthetic Linux server. Tune a rule to fire on a critical config change without false alarms from a package update, and record a finding.
**Objective:** Interpret Wazuh FIM/vulnerability events, write a rule, and triage a finding.
**Environment:** `soc-sim:8080` (`/wazuh/alerts`, `/wazuh/agent`, `/wazuh/rule/test`).
**Tasks:** (1) Identify critical FIM change; (2) Write a rule excluding package-update noise; (3) Match a vulnerability finding to asset criticality; (4) Write disposition.
**Hints:** (10m) Compare path and checksum fields; (35m) Package updates touch `/usr` not `/etc/ssh`; (65m) Vulnerability detector match needs CVSS + asset context.
**Test steps:** `/wazuh/alerts` returns data; rule test returns `match` for critical and `no_match` benign → `tuned`; POST finding → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Endpoint Detection with Wazuh": FIM/decoder/rule model; triage ticket; 3-question quiz.
**Instructor key:** `/etc/ssh/sshd_config` changed outside change window; rule excludes `/var/lib/dpkg`; vulnerability `CVE-2026-0002` on `fs02`.
**Alignment:** competencies `LIN-022`, `WIN-017`, `SOC-001`, `TH-003`; NICE `PD-WRL-001`, `DD-WRL-001`, `PD-WRL-003`; ATT&CK `T1562.001`, `T1078`, `T1068`.
**Defensive takeaway:** Endpoint detection needs file path, user, process, and time context; tune rules against known operational noise.

### `soc-5-1-alert-triage-case-management`

**Title:** Alert Triage and Case Management · **Track/Level:** soc / 5 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `soc-2-1-network-detection-suricata`, `soc-4-1-endpoint-detection-wazuh`
**Flag:** `OCR{case_escalated_with_evidence_owner_and_confidence}`
**Scenario:** Three alerts arrive for one incident: a blocked malware download, a suspicious login, and a scanner finding. Triage each into a case with severity, owner, escalation, and evidence links.
**Objective:** Run a consistent triage workflow and produce an auditable case record.
**Environment:** `soc-sim:8080` (`/queue`, `/cases`, `/cases/{id}/update`).
**Tasks:** (1) Read alerts; (2) Assign severity and owner; (3) Escalate the correlated cluster, close noise with reason; (4) Attach evidence and confidence to the case.
**Hints:** (5m) Correlate by host/user before deciding; (25m) Closing as benign requires evidence; (45m) Case notes need next action and owner.
**Test steps:** `/queue` returns three alerts; Python checks generated case includes owner, severity, evidence, confidence → `case_valid`; POST case digest → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Alert Triage and Case Management": triage matrix; case note template; 3-question quiz.
**Instructor key:** Malware download + login on same host = high severity escalate; scan finding = lower priority ticket.
**Alignment:** competencies `SOC-001`, `SOC-002`, `SOC-003`, `IR-002`; NICE `PD-WRL-003`, `PD-WRL-001`, `IO-WRL-004`; ATT&CK `T1204`, `T1078`, `T1046`.
**Defensive takeaway:** Triage is a repeatable decision process; every closure or escalation needs a reason and an owner.

### `soc-6-1-detection-as-code`

**Title:** Detection as Code · **Track/Level:** soc / 6 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 400 · **Prerequisites:** `soc-2-1-network-detection-suricata`, `soc-4-1-endpoint-detection-wazuh`
**Flag:** `OCR{pipeline_rejects_unreviewed_sigma_rule}`
**Scenario:** A local CI fixture validates Sigma rules and deploys them to a mock SIEM only when the pull request passes tests and review. Break the pipeline's review gate in a branch fixture, show the rejection, and repair the rule plus test.
**Objective:** Treat detections as reviewed code: test positive/negative cases, require review, and deploy only passing rules.
**Environment:** `soc-sim:8080` (`/pipeline/run`, `/pipeline/repo`; local JSON fixture, no live GitHub org).
**Tasks:** (1) Inspect rule tests and review policy; (2) Submit a failing rule and record rejection reason; (3) Fix rule and add benign test; (4) Show passing deploy to mock SIEM with version/hash.
**Hints:** (10m) A rule change is a code change; (35m) Missing negative test must block; (60m) Record commit/rule hash as deploy evidence.
**Test steps:** `/pipeline/repo` returns fixture; run with bad rule → `rejected`; fixed rule + test → `deployed`; POST rule hash → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Detection as Code": pipeline stages; rule review checklist; 3-question quiz.
**Instructor key:** Bad rule lacks `falsepositives` and negative test; fix adds both; deploy records sha256 of rule.
**Alignment:** competencies `SIEM-006`, `APP-012`, `TH-008`, `PROF-001`; NICE `DD-WRL-003`, `DD-WRL-004`, `DD-WRL-005`; ATT&CK `T1562`, `T1059`, `T1071`.
**Defensive takeaway:** Versioned, tested, reviewed detections keep a SOC consistent; untracked rule edits are supply-chain risk.

### `soc-7-1-host-defense-fail2ban`

**Title:** Host Defense with Fail2Ban · **Track/Level:** soc / 7 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 300 · **Prerequisites:** `soc-1-1-telemetry-foundations`
**Flag:** `OCR{fail2ban_jail_blocks_brute_force_without_self_lockout}`
**Scenario:** A synthetic SSH auth log shows a password-spray burst from a synthetic attacker and a legitimate admin failing twice. Configure a Fail2Ban-style jail that blocks the burst, uses a safe bantime/findtime, and whitelists the admin management range.
**Objective:** Write a host defense rule with safe thresholds, whitelist, and verification; explain lockout risk.
**Environment:** `soc-sim:8080` (`/auth/ssh.log`, `/fail2ban/apply`, `/fail2ban/status`).
**Tasks:** (1) Parse failed logins and identify burst source; (2) Configure jail threshold/findtime/bantime; (3) Whitelist management host; (4) Verify block and that admin path is not blocked.
**Hints:** (5m) Count failures per source and window; (25m) A one-failure permanent ban locks out users; (45m) Whitelist should be narrow and logged.
**Test steps:** `/auth/ssh.log` returns entries; apply config returns `applied`; status shows burst source banned and admin not banned → `banned`, `admin_ok`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "Host Defense with Fail2Ban": jail settings table; lockout risk; 3-question quiz.
**Instructor key:** Burst source `10.20.9.99` banned; admin `10.20.1.10` whitelisted; jail threshold 5/10m, ban 1h.
**Alignment:** competencies `LIN-021`, `LIN-023`, `SOC-001`, `PROF-003`; NICE `PD-WRL-004`, `DD-WRL-001`, `PD-WRL-001`; ATT&CK `T1110`, `T1021.004`.
**Defensive takeaway:** Automated blocking must protect users too: narrow thresholds, time-boxed bans, logged whitelists, and monitoring for lockout anomalies.

### `soc-8-1-security-onion-capstone`

**Title:** Security Onion Capstone · **Track/Level:** soc / 8 · **Difficulty:** advanced · **Minutes:** 150 · **Points:** 600 · **Prerequisites:** `soc-1-1-telemetry-foundations`, `soc-2-1-network-detection-suricata`, `soc-3-1-network-metadata-zeek`, `soc-4-1-endpoint-detection-wazuh`, `soc-5-1-alert-triage-case-management`, `soc-6-1-detection-as-code`, `soc-7-1-host-defense-fail2ban`
**Flag:** `OCR{full_soc_investigation_case_and_detection_update}`
**Scenario:** One synthetic multi-source intrusion: endpoint, Zeek, Suricata, and Wazuh alerts from one host. Run the SOC loop from alert to case to detection update to lessons learned. Security Onion is modelled by a local simulator; the optional real profile is out of scope for small hosts.
**Objective:** Correlate multi-source evidence, document an incident case, improve a detection rule, and brief stakeholders.
**Environment:** `soc-sim:8080` combined endpoints; notes stored in session only.
**Tasks:** (1) Triage and correlate; (2) Build timeline with UIDs/event IDs; (3) Contain (revoke user, isolate host simulation); (4) Update one detection rule; (5) Write executive summary + lessons learned.
**Hints:** (20m) Start from the alert with the strongest confidence; (60m) The timeline needs at least four sources; (110m) Lessons learned must name one control gap.
**Test steps:** Python validates report contains four source citations, case owner, rule change, lesson → `report_complete`; POST digest → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `detection_or_case_update`. Report questions: what telemetry supports the decision, what is the disposition, and how would you detect recurrence?
**Workbook / quiz:** "SOC Capstone": case template; executive summary checklist; 5-question concept check.
**Instructor key:** Same synthetic intrusion chain as DET-07, with a misconfigured Wazuh rule as the detection gap; accepted report cites the rule change and containment order.
**Alignment:** competencies `SOC-001`, `SOC-002`, `TH-005`, `IR-001`, `IR-007`, `PROF-009`; NICE `PD-WRL-003`, `PD-WRL-001`, `DD-WRL-003`; ATT&CK `T1059.001`, `T1071.004`, `T1003.001`, `T1562.001`.
**Defensive takeaway:** A SOC succeeds when alert, case, detection, and communication form one evidence-backed loop.

## Platform Engineering (`platform`)

### `platform-1-1-docker-container-security`

**Title:** Docker and Container Security · **Track/Level:** platform / 1 · **Difficulty:** beginner · **Minutes:** 75 · **Points:** 250 · **Prerequisites:** none
**Flag:** `OCR{privileged_container_exposes_host_mount}`
**Scenario:** A synthetic Docker configuration review exposes a container running privileged with the host root mounted and a hardcoded secret in its environment. Identify the three issues and write a hardened compose fragment.
**Objective:** Review container configuration, recognise privilege escalation and secret exposure, and apply least privilege.
**Environment:** `platform-sim:8080` (`/compose/unsafe`, `/compose/harden`, `/validate`); static fixture only, no host Docker socket.
**Tasks:** (1) Inspect compose fixture; (2) Identify `privileged`, host bind, and env secret; (3) Write safe alternatives; (4) Validate summary.
**Hints:** (5m) Read `security_opt`, `volumes`, and `environment`; (25m) Capabilities beat privileged; (50m) Secrets belong in a secret store, not env.
**Test steps:** `/compose/unsafe` returns YAML fixture; Python finds three issues → `findings_ok`; POST hardened summary → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Docker and Container Security": capabilities table; compose hardening checklist; 3-question quiz.
**Instructor key:** Fixes: drop capabilities, read-only rootfs, non-root user, no host bind, secret via mounted secret file.
**Alignment:** competencies `APP-015`, `APP-016`, `APP-017`, `LIN-019`; NICE `DD-WRL-003`, `DD-WRL-004`, `DD-WRL-005`; ATT&CK `T1610`, `T1611`, `T1552.001`.
**Defensive takeaway:** Containers share the kernel; least privilege, read-only filesystems, and external secrets are baseline.

### `platform-2-1-kubernetes-hardening`

**Title:** Kubernetes Fundamentals and Hardening · **Track/Level:** platform / 2 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `platform-1-1-docker-container-security`
**Flag:** `OCR{privileged_pod_and_overbroad_service_account}`
**Scenario:** A mock cluster manifest set includes a privileged pod, a service account bound to cluster-admin, and no NetworkPolicy. Identify each, apply the simulated policy fix, and verify the manifest gate.
**Objective:** Apply Kubernetes RBAC, Pod Security, and network policy; explain blast radius.
**Environment:** `platform-sim:8080` (`/k8s/manifests`, `/k8s/apply`, `/k8s/check`); single-node mock validator.
**Tasks:** (1) Find privileged pod and overbroad binding; (2) Add NetworkPolicy default-deny; (3) Patch service account scope; (4) Validate.
**Hints:** (10m) Check `securityContext` and `ClusterRoleBinding`; (35m) A default-deny policy needs explicit allow for DNS; (65m) Service account tokens should be projected and short-lived.
**Test steps:** manifests endpoint returns YAML; Python detects issues → `issues_found`; apply fix returns `valid`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Kubernetes Hardening": RBAC model; PSS/NetworkPolicy table; 3-question quiz.
**Instructor key:** `debug` pod privileged; `ci-runner` bound cluster-admin; add restricted PSS, scoped role, default-deny + DNS allow, automountServiceAccountToken false.
**Alignment:** competencies `APP-018`, `APP-019`, `APP-020`, `CLD-007`; NICE `DD-WRL-003`, `DD-WRL-004`, `IO-WRL-005`; ATT&CK `T1610`, `T1552.001`, `T1613`.
**Defensive takeaway:** Kubernetes security is RBAC + admission + network policy + least-privileged identities; any one alone is incomplete.

### `platform-3-1-cicd-pipeline-security`

**Title:** CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check · **Track/Level:** platform / 3 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `platform-1-1-docker-container-security`
**Flag:** `OCR{unpinned_action_exfiltrates_token}`
**Scenario:** A local workflow fixture uses an unpinned third-party action in a pull_request_target workflow and echoes a secret. Identify the pipeline flaw, simulate the exploit, and write a hardened workflow plus secret hygiene.
**Objective:** Apply least-privilege CI permissions, pin actions by SHA, separate untrusted PR code, and scan dependencies.
**Environment:** `platform-sim:8080` (`/ci/workflows`, `/ci/run`, `/ci/scan`); mock runner only.
**Tasks:** (1) Inspect permissions and event triggers; (2) Simulate token exfiltration; (3) Write hardened workflow with `permissions: contents: read` and pinned SHAs; (4) Add Dependency-Check/Sonar gate summary.
**Hints:** (10m) `pull_request_target` with checkout of PR code is dangerous; (35m) Token permissions default too broad; (60m) A scan gate without fail policy is theatre.
**Test steps:** workflow fixture returned; Python finds unpinned action + write token → `pipeline_flaw`; hardened fixture validates → `hardened`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "CI/CD Pipeline Security": trigger matrix; token permission table; 3-question quiz.
**Instructor key:** `thirdparty/action@v1` in `pull_request_target` with `contents: write` and secrets env; fix pin SHA, least perms, no secrets to PR jobs, OIDC short-lived token.
**Alignment:** competencies `APP-012`, `APP-013`, `APP-014`, `PROF-003`; NICE `DD-WRL-004`, `DD-WRL-005`, `DD-WRL-003`; ATT&CK `T1195.002`, `T1552.001`, `T1525`.
**Defensive takeaway:** CI/CD is production infrastructure; treat triggers, tokens, third-party actions, and artifacts as attack surface.

### `platform-4-1-terraform-iac-security`

**Title:** Terraform and Infrastructure as Code · **Track/Level:** platform / 4 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `platform-2-1-kubernetes-hardening`
**Flag:** `OCR{terraform_state_contains_plaintext_secret_and_public_bucket}`
**Scenario:** A Terraform plan fixture creates a publicly readable storage bucket and puts a secret in a plaintext output/state. Review plan JSON, fix both, and explain state security.
**Objective:** Review IaC plans for exposure and secrets, apply secure defaults, and protect state.
**Environment:** `platform-sim:8080` (`/iac/plan`, `/iac/fix`, `/iac/check`).
**Tasks:** (1) Read plan resources and outputs; (2) Find public ACL and sensitive output; (3) Apply fix: private bucket, encrypted remote state, no secrets in outputs; (4) Validate.
**Hints:** (10m) Look at ACL/PublicAccessBlock and output values; (35m) State holds everything Terraform knows; (60m) A sensitive flag only hides display, not storage.
**Test steps:** `/iac/plan` returns plan JSON; Python detects public bucket + secret output → `iac_issues`; fixed plan validates → `secure`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Terraform and IaC Security": plan review checklist; state protection; 3-question quiz.
**Instructor key:** `aws_s3_bucket_acl = public-read`, output `db_password`; fix private + block public access + remote encrypted state + secret manager data source without output.
**Alignment:** competencies `APP-012`, `APP-013`, `CLD-005`, `CLD-007`; NICE `DD-WRL-004`, `DD-WRL-005`, `IO-WRL-006`; ATT&CK `T1530`, `T1552.001`, `T1078.004`.
**Defensive takeaway:** IaC mistakes become cloud-wide faster than manual ones. Review plans, default deny, and treat state as sensitive production data.

### `platform-5-1-ansible-configuration-management`

**Title:** Ansible and Configuration Management · **Track/Level:** platform / 5 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `platform-1-1-docker-container-security`
**Flag:** `OCR{ansible_playbook_runs_as_root_with_no_log_false}`
**Scenario:** A playbook fixture sets `no_log: false` around a password task, uses `shell` with untrusted input, and leaves SSH password auth enabled. Find each issue, fix the playbook, and validate with a dry-run check.
**Objective:** Apply secure configuration management: least privilege, no logged secrets, validated changes, and vault/secret handling.
**Environment:** `platform-sim:8080` (`/ansible/playbooks`, `/ansible/lint`, `/ansible/apply`).
**Tasks:** (1) Lint and read playbook; (2) Identify secret logging and injection risk; (3) Fix with `no_log: true`, argument-safe modules, vault reference; (4) Validate dry run.
**Hints:** (10m) `shell` with templated variables is a code smell; (30m) `no_log` belongs on tasks that touch secrets; (55m) Dry-run first, then limited host scope.
**Test steps:** playbook fixture returned; Python detects issues → `playbook_issues`; fixed playbook lints clean → `lint_ok`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Ansible and Configuration Management": task checklist; secret handling; 3-question quiz.
**Instructor key:** `user: password={{ db_pass }}` with `no_log: false` and `shell: echo {{ input }}`; fix `no_log: true`, use `ansible.builtin.user` with vault variable, replace shell with `command`/argument list.
**Alignment:** competencies `APP-012`, `APP-013`, `LIN-019`, `APP-015`; NICE `DD-WRL-004`, `DD-WRL-003`, `IO-WRL-006`; ATT&CK `T1562`, `T1552.001`, `T1059`.
**Defensive takeaway:** Configuration management is privileged automation; lint it, vault its secrets, and keep it idempotent and reviewable.

### `platform-6-1-cilium-ebpf-hubble`

**Title:** Cilium eBPF Networking, Security, and Hubble · **Track/Level:** platform / 6 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `platform-2-1-kubernetes-hardening`
**Flag:** `OCR{cilium_network_policy_denies_lateral_flow_hubble_observes_drop}`
**Scenario:** A mock Cilium policy simulator has two namespaces and one allowed frontend→api flow. Write a L4/L7 network policy that blocks lateral movement from a compromised frontend pod to a database namespace, then verify the simulated Hubble flow verdict is `DROPPED`.
**Objective:** Apply Cilium network policy, interpret Hubble flow verdicts, and explain eBPF observability limits.
**Environment:** `platform-sim:8080` (`/cilium/policies`, `/cilium/simulate`, `/cilium/hubble`).
**Tasks:** (1) Map intended flows; (2) Write default-deny plus explicit allow DNS/api; (3) Simulate compromised flow and show drop; (4) Explain what Hubble sees and what it does not.
**Hints:** (10m) Cilium policy selects endpoints by labels; (35m) DNS egress is easy to forget; (65m) A drop verdict needs a policy trace; a missing flow may be no traffic.
**Test steps:** policy simulator accepts YAML fixture; Python checks allow frontend→api and deny frontend→db → `policy_ok`; simulate returns `DROPPED`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Cilium eBPF and Hubble": endpoint label map; Hubble verdict table; 3-question quiz.
**Instructor key:** Policy matches `app=api` on ingress from `app=frontend`; denies `app=db` namespace; Hubble shows `DROPPED` with policy name.
**Alignment:** competencies `APP-020`, `APP-017`, `NET-008`, `NET-031`; NICE `DD-WRL-003`, `DD-WRL-004`, `IO-WRL-004`; ATT&CK `T1613`, `T1046`, `T1071`.
**Defensive takeaway:** eBPF policy enforces identity-based flows; observability helps only when paired with explicit policy intent and a tested allowlist.

### `platform-7-1-calico-network-policy`

**Title:** Calico Network Policy and eBPF · **Track/Level:** platform / 7 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `platform-6-1-cilium-ebpf-hubble`
**Flag:** `OCR{calico_global_policy_blocks_metadata_egress}`
**Scenario:** A mock Calico policy simulator exposes a pod that can reach the cloud metadata IP. Write a GlobalNetworkPolicy that denies egress to the metadata address while allowing DNS and application egress, and compare Calico policy semantics with Cilium.
**Objective:** Write Calico network policy, test egress controls, and explain CNI policy differences without running two CNIs at once.
**Environment:** `platform-sim:8080` (`/calico/policies`, `/calico/simulate`).
**Tasks:** (1) Simulate current allowed flows; (2) Write deny-metadata + allow-DNS/app policy with proper selector; (3) Simulate attack flow returns denied; (4) Compare Calico vs Cilium model in one paragraph.
**Hints:** (10m) Metadata endpoint is link-local; (35m) Calico policy is deny/allow ordered with explicit egress; (65m) The scenario uses one CNI — do not mix.
**Test steps:** simulator current flow returns `allowed_metadata`; policy fixture validates → `policy_ok`; simulate again returns `denied`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Calico Network Policy": policy ordering; egress controls; 3-question quiz.
**Instructor key:** GlobalNetworkPolicy with order low, selector all pods, egress deny `169.254.169.254/32`, allow DNS 53 and app CIDR; note Calico and Cilium are alternatives, not a stack.
**Alignment:** competencies `APP-020`, `APP-017`, `NET-008`, `NET-023`; NICE `DD-WRL-003`, `DD-WRL-004`, `IO-WRL-004`; ATT&CK `T1552.005`, `T1613`, `T1046`.
**Defensive takeaway:** Cloud metadata is a credential endpoint; block it from workloads unless required and policy-test every egress exception.

### `platform-8-1-istio-service-mesh`

**Title:** Istio Service Mesh — mTLS, Authorization, and Traffic Shift · **Track/Level:** platform / 8 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `platform-6-1-cilium-ebpf-hubble`
**Flag:** `OCR{istio_permissive_mtls_and_missing_authz_allow_spoof}`
**Scenario:** A mock Istio mesh runs in permissive mTLS mode and a workload trusts the `x-user` header from any caller. Enable strict mTLS, write an AuthorizationPolicy requiring authenticated principals, remove header trust, and simulate a spoofed request being denied.
**Objective:** Apply mesh identity, mTLS strictness, and authorization policy; explain what the mesh does not cover.
**Environment:** `platform-sim:8080` (`/istio/mesh`, `/istio/apply`, `/istio/simulate`).
**Tasks:** (1) Read mesh config and peer auth; (2) Apply strict mTLS + deny-by-default authz; (3) Simulate spoofed header request returns denied; (4) State mesh limit (host-level, egress bypass).
**Hints:** (10m) Permissive accepts plaintext and mTLS; (35m) AuthorizationPolicy principals use SPIFFE IDs; (65m) Mesh policy does not cover off-mesh traffic.
**Test steps:** mesh fixture returns `permissive`; apply policy returns `strict`; simulate spoof returns `DENIED`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Istio Service Mesh": SPIFFE identity; authz policy structure; 3-question quiz.
**Instructor key:** PeerAuthentication `mode: STRICT`; AuthorizationPolicy allow only `cluster.local/ns/app/sa/frontend` to `/api`; strip `x-user`; note mesh bypass via direct pod IP if host network.
**Alignment:** competencies `APP-020`, `APP-018`, `WEB-007`, `NET-015`; NICE `DD-WRL-003`, `DD-WRL-004`, `IO-WRL-005`; ATT&CK `T1557`, `T1078`, `T1613`.
**Defensive takeaway:** A mesh gives workload identity and policy, but only strict mTLS and deny-by-default authz make it a trust boundary; off-mesh paths remain.

### `platform-9-1-platform-engineering-capstone`

**Title:** Platform Engineering Capstone — Secure Delivery Pipeline · **Track/Level:** platform / 9 · **Difficulty:** advanced · **Minutes:** 150 · **Points:** 600 · **Prerequisites:** `platform-1-1-docker-container-security`, `platform-2-1-kubernetes-hardening`, `platform-3-1-cicd-pipeline-security`, `platform-4-1-terraform-iac-security`, `platform-5-1-ansible-configuration-management`, `platform-6-1-cilium-ebpf-hubble`, `platform-7-1-calico-network-policy`, `platform-8-1-istio-service-mesh`
**Flag:** `OCR{secure_platform_delivery_end_to_end_evidence}`
**Scenario:** Build and defend a mock delivery path: container image build → signed supply chain → Kubernetes deployment with restricted policy → Terraform-provisioned namespace → Ansible baseline → mesh policy. One component in the provided fixture is deliberately misconfigured; find it, fix it, and produce a review report.
**Objective:** Evaluate an end-to-end platform change for security and operability, and produce evidence-backed findings and remediation.
**Environment:** `platform-sim:8080` combined fixtures; notes local only.
**Tasks:** (1) Review all stages and list trust boundaries; (2) Identify the single planted flaw; (3) Apply fix across fixtures and validate; (4) Write a platform security review with one residual risk.
**Hints:** (20m) Walk the artifact from source to running pod; (60m) Signing or policy alone is not enough if admission allows privileged pods; (110m) Report must cite component, evidence, fix, and residual risk.
**Test steps:** Python validates all stage fixtures and report fields → `review_complete`; POST digest → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `remediation_fix`. Report questions: which boundary or configuration failed, what evidence proves it, and how is the fix verified?
**Workbook / quiz:** "Platform Engineering Capstone": delivery path diagram; review template; 5-question concept check.
**Instructor key:** Planted flaw is an unsigned image admitted by a mutable tag and missing admission restriction; fix pin digest + verify signature + restrict PSS, then rerun.
**Alignment:** competencies `APP-012`, `APP-015`, `APP-020`, `PROF-010`, `PROF-003`; NICE `DD-WRL-003`, `DD-WRL-004`, `DD-WRL-005`; ATT&CK `T1195.002`, `T1610`, `T1611`, `T1525`.
**Defensive takeaway:** Platform security is a path, not a product: every stage must verify the artifact it receives and restrict what it can do.

## Network Engineering and Infrastructure (`neteng`)

### `neteng-1-1-netbox-source-of-truth`

**Title:** Network Source of Truth with NetBox · **Track/Level:** neteng / 1 · **Difficulty:** beginner · **Minutes:** 60 · **Points:** 200 · **Prerequisites:** none
**Flag:** `OCR{netbox_site_prefix_vlan_mismatch_found}`
**Scenario:** A mock NetBox API holds sites, racks, devices, interfaces, prefixes, and VLANs for a small campus. One interface is assigned to a VLAN that does not match its prefix. Find the mismatch, correct it via the mock API, and verify.
**Objective:** Read a network source-of-truth model and reconcile IPAM/VLAN/device data.
**Environment:** `net-sim:8080` (`/netbox/api/sites`, `/prefixes`, `/vlans`, `/devices`, `/interfaces`).
**Tasks:** (1) Query sites/prefixes/VLANs; (2) Join interface VLAN and prefix allocation; (3) Find inconsistency; (4) Update mock record and verify.
**Hints:** (5m) A prefix carries a VLAN id; (20m) Join on prefix containment; (40m) Fix the record, not the query.
**Test steps:** API endpoints return 200; Python finds mismatched interface → `mismatch`; PATCH mock interface returns updated → `fixed`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Network Source of Truth with NetBox": data model diagram; IPAM reconciliation; 3-question quiz.
**Instructor key:** `sw-access-02 Gi0/12` has VLAN 20 but sits in prefix 10.20.20.0/24 which is VLAN 30; fix interface VLAN to 30.
**Alignment:** competencies `NET-034`, `NET-008`, `NET-011`, `NET-014`; NICE `IO-WRL-004`, `IO-WRL-005`, `PD-WRL-001`; ATT&CK `T1595`, `T1016`.
**Defensive takeaway:** A source of truth is only useful when it is reconciled; automate drift checks for VLAN/prefix/device data.

### `neteng-2-1-librenms-monitoring`

**Title:** Monitoring with LibreNMS · **Track/Level:** neteng / 2 · **Difficulty:** beginner · **Minutes:** 60 · **Points:** 200 · **Prerequisites:** `neteng-1-1-netbox-source-of-truth`
**Flag:** `OCR{snmp_interface_flap_missed_alert_threshold}`
**Scenario:** A mock LibreNMS poller shows interface counters and alerts. One uplink is flapping below the configured alert threshold. Adjust the rule, verify the alert fires, and document the SNMP polling security note (SNMPv3, ACL).
**Objective:** Interpret SNMP polling data, tune an alert, and secure the polling path.
**Environment:** `net-sim:8080` (`/librenms/device/sw-core`, `/librenms/alerts`, `/librenms/rules`).
**Tasks:** (1) Read counters/events; (2) Find the flap; (3) Adjust threshold and verify alert; (4) Write SNMPv3/ACL recommendation.
**Hints:** (5m) Look at link transition count; (20m) Threshold must cover the flap window; (40m) SNMPv1/v2c communities are shared secrets in cleartext.
**Test steps:** `/librenms/device/sw-core` returns counters; Python finds flap → `flap_found`; rule update returns alert fired → `alert_fired`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Monitoring with LibreNMS": polling flow; SNMP security; 3-question quiz.
**Instructor key:** Uplink `Gi0/24` flaps 6 times in 10 min while threshold requires 10; set window 10m threshold 4; SNMPv3 authPriv + management ACL.
**Alignment:** competencies `NET-025`, `NET-032`, `NET-033`, `NET-034`; NICE `IO-WRL-004`, `PD-WRL-001`, `DD-WRL-001`; ATT&CK `T1016`, `T1590`, `T1562`.
**Defensive takeaway:** Monitoring is detection for infrastructure; tune thresholds to operational history and run SNMPv3 with least-privilege ACLs.

### `neteng-3-1-oxidized-config-backup`

**Title:** Configuration Backup with Oxidized · **Track/Level:** neteng / 3 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 300 · **Prerequisites:** `neteng-1-1-netbox-source-of-truth`
**Flag:** `OCR{config_drift_detected_between_backup_and_running}`
**Scenario:** A mock Oxidized repository has device config history and diffs. A running config differs from the last approved backup (rogue ACL change). Identify the device, the diff line, and the rollback/approval action.
**Objective:** Detect configuration drift, interpret diffs, and use backups for rolled-back change with audit evidence.
**Environment:** `net-sim:8080` (`/oxidized/devices`, `/oxidized/diff`, `/oxidized/restore`).
**Tasks:** (1) List devices and last backup; (2) Diff latest vs prior; (3) Identify unauthorized change; (4) Simulate restore and describe change control.
**Hints:** (5m) Check per-device diff timestamps; (25m) ACL changes often start with `access-list`; (45m) Restore must be approved and recorded.
**Test steps:** `/oxidized/devices` returns devices; diff endpoint returns changed line → `drift_found`; restore endpoint returns `restored`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Configuration Backup with Oxidized": backup lifecycle; drift alert; 3-question quiz.
**Instructor key:** `fw-edge-01` ACL `permit any any` added at 02:14 with no change ticket; restore prior config and open incident.
**Alignment:** competencies `NET-034`, `NET-015`, `PROF-003`, `IR-003`; NICE `IO-WRL-004`, `DD-WRL-001`, `PD-WRL-001`; ATT&CK `T1562.004`, `T1078`, `T1565`.
**Defensive takeaway:** Config backup is a control only if diffs are monitored and restores are authorised, logged, and tested.

### `neteng-4-1-opnsense-segmentation`

**Title:** Firewall and Segmentation with OPNsense/pfSense · **Track/Level:** neteng / 4 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `neteng-2-1-librenms-monitoring`
**Flag:** `OCR{allow_any_rule_bypasses_segmentation_between_user_and_ot}`
**Scenario:** A mock firewall rule set for a small utility separates IT, management, and OT VLANs. An `allow any` rule above the OT policy lets users reach a PLC segment. Find the shadowed rule, reorder/fix, and test intended vs unintended flows.
**Objective:** Read firewall rules with ordering, write least-privilege policy, and test flows.
**Environment:** `net-sim:8080` (`/firewall/rules`, `/firewall/test`, `/zones`).
**Tasks:** (1) Read zones/rules; (2) Find shadowed rule; (3) Apply fixed rule set with default deny; (4) Test allowed flow and blocked OT flow.
**Hints:** (10m) Order matters top-down; (30m) Default deny must come after intended allows; (60m) Test both directions, not only one.
**Test steps:** rules endpoint returns JSON; Python finds `allow any` above OT deny → `shadowed_rule`; test flow user→OT returns `blocked`, app→db allowed; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Firewall and Segmentation": rule ordering; zone design; 3-question quiz.
**Instructor key:** Rule #3 allow any-any shadows #7 deny IT→OT; move/delete, allow only management jump host to PLC port 502; verify.
**Alignment:** competencies `OT-012`, `NET-015`, `NET-023`, `PROF-003`; NICE `PD-WRL-004`, `IO-WRL-004`, `DD-WRL-001`; ATT&CK `T1562.004`, `T1046`, `T1021`.
**Defensive takeaway:** Firewall security is rule ordering plus explicit deny; a permissive shadow rule defeats every good rule below it.

### `neteng-5-1-packetfence-zero-trust`

**Title:** NAC and Zero Trust with PacketFence · **Track/Level:** neteng / 5 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `neteng-4-1-opnsense-segmentation`
**Flag:** `OCR{unregistered_device_on_iot_vlan_no_quarantine}`
**Scenario:** A mock PacketFence policy engine has an unregistered device on the IoT VLAN. Registration, profiling, and quarantine rules are mis-scoped so the device gets full access. Identify the device, fix the policy, and verify quarantine.
**Objective:** Apply NAC policy: identify device, assign network profile, quarantine unregistered, and log the decision.
**Environment:** `net-sim:8080` (`/pf/devices`, `/pf/policies`, `/pf/apply`, `/pf/status`).
**Tasks:** (1) List devices and registration state; (2) Find unregistered device with open access; (3) Apply quarantine VLAN/policy; (4) Write logging/alert evidence.
**Hints:** (10m) Compare `registered` with VLAN assignment; (30m) IoT devices may need a registration exception with owner; (55m) Quarantine needs a remediation path.
**Test steps:** `/pf/devices` returns rows; Python finds unregistered full-access device → `unregistered_open`; apply policy returns quarantined → `quarantined`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "NAC and Zero Trust with PacketFence": onboarding flow; quarantine design; 3-question quiz.
**Instructor key:** Device `camera-17` unregistered on VLAN 40 with allow-all policy; move to quarantine VLAN 999 and require sponsor approval.
**Alignment:** competencies `NET-005`, `NET-008`, `NET-034`, `PROF-003`; NICE `IO-WRL-004`, `PD-WRL-001`, `IO-WRL-005`; ATT&CK `T1200`, `T1046`, `T1078`.
**Defensive takeaway:** Zero trust starts with knowing your devices and denying unknown ones by default, with an owned exception path.

### `neteng-6-1-openiam-identity-integration`

**Title:** Identity Integration with OpenIAM · **Track/Level:** neteng / 6 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 400 · **Prerequisites:** `neteng-1-1-netbox-source-of-truth`, `neteng-5-1-packetfence-zero-trust`
**Flag:** `OCR{netadmin_role_derived_from_stale_hr_group}`
**Scenario:** A mock OpenIAM provisioning bridge grants network admin access from an HR group attribute. A stale group entry gives a vendor contractor network admin. Trace the mapping, fix the role rule, and verify provisioning.
**Objective:** Connect identity lifecycle to network access and enforce least privilege through role mapping.
**Environment:** `net-sim:8080` (`/openiam/users`, `/openiam/roles`, `/openiam/provision`).
**Tasks:** (1) Read role mappings; (2) Find stale membership granting netadmin; (3) Fix role mapping to approved group; (4) Verify user loses netadmin and keeps required read role.
**Hints:** (10m) Follow user→group→role; (35m) Contractors need time-bound access; (60m) A role change must revoke sessions.
**Test steps:** `/openiam/users` rows; Python finds contractor with `netadmin` from stale group → `stale_mapping`; provision after fix returns `least_privilege`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Identity Integration with OpenIAM": role mapping diagram; JML flow; 3-question quiz.
**Instructor key:** `vendor1` in `hr-contractors-old`; fix mapping to `net-read` + time-bound `net-ops` approval; revoke sessions.
**Alignment:** competencies `WIN-002`, `NET-034`, `CLD-007`, `PROF-003`; NICE `IO-WRL-005`, `IO-WRL-006`, `IO-WRL-004`; ATT&CK `T1078`, `T1098`, `T1562`.
**Defensive takeaway:** Network access must follow identity lifecycle; role mappings need owners, expiry, and re-verification.

### `neteng-7-1-napalm-network-automation`

**Title:** Network Automation with NAPALM · **Track/Level:** neteng / 7 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 400 · **Prerequisites:** `neteng-3-1-oxidized-config-backup`, `neteng-4-1-opnsense-segmentation`
**Flag:** `OCR{napalm_validate_catches_missing_ntp_before_commit}`
**Scenario:** A mock NAPALM change workflow proposes an interface/VLAN change across two simulated switches. One template removes NTP configuration; the validation check should fail before commit. Fix the template, validate, and commit only the approved change.
**Objective:** Apply a safe automation loop: retrieve state, render intended config, validate, diff, commit, verify.
**Environment:** `net-sim:8080` (`/napalm/devices`, `/napalm/validate`, `/napalm/commit`, `/napalm/state`).
**Tasks:** (1) Retrieve current state; (2) Render intended change; (3) Validate and find NTP regression; (4) Fix template and commit; verify state.
**Hints:** (10m) Compare intended vs running with diff; (30m) Validation rules include NTP/DNS/management reachability; (60m) A commit without verify is incomplete.
**Test steps:** `/napalm/validate` on bad template returns `validation_failed`; fixed template returns `valid`; commit returns `committed`; state verify returns `ntp_ok`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Network Automation with NAPALM": automation loop; validation rules; 3-question quiz.
**Instructor key:** Template omitted `ntp server 10.20.1.5`; add line, validate all devices, commit, verify.
**Alignment:** competencies `NET-015`, `NET-026`, `NET-034`, `APP-012`; NICE `IO-WRL-004`, `DD-WRL-004`, `PD-WRL-001`; ATT&CK `T1562`, `T1078`, `T1498`.
**Defensive takeaway:** Network automation needs validation gates and post-change verification; one missing line can break time sync and monitoring.

### `neteng-8-1-openvswitch-mininet`

**Title:** Open vSwitch and Mininet Virtual Networks · **Track/Level:** neteng / 8 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `neteng-4-1-opnsense-segmentation`
**Flag:** `OCR{flow_rule_missing_vlan_tag_breaks_isolation}`
**Scenario:** A mock Open vSwitch/Mininet topology has three hosts across two VLANs and one OpenFlow rule that strips VLAN tags, allowing cross-VLAN communication. Inspect flows, reproduce the leak in the simulator, fix the flow, and verify isolation.
**Objective:** Understand virtual switching, VLAN isolation, and OpenFlow flow inspection in a simulated topology.
**Environment:** `net-sim:8080` (`/ovs/switches`, `/ovs/flows`, `/ovs/simulate`, `/ovs/apply`).
**Tasks:** (1) Read topology and flow table; (2) Simulate cross-VLAN ping; (3) Fix flow rule to preserve VLAN; (4) Verify isolated and intended paths.
**Hints:** (10m) Look for `actions=strip_vlan`; (35m) Hosts in different VLANs should not ARP; (60m) Flow priority and match fields matter.
**Test steps:** `/ovs/flows` returns table; Python detects strip_vlan leaking → `flow_leak`; apply fix returns `isolated`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Open vSwitch and Mininet": VLAN/flow table; isolation tests; 3-question quiz.
**Instructor key:** Flow `priority=100, actions=strip_vlan,output:2` allows VLAN 10→20; fix with proper VLAN pop/push or port VLAN config; verify.
**Alignment:** competencies `NET-008`, `NET-009`, `NET-004`, `NET-015`; NICE `IO-WRL-004`, `PD-WRL-004`, `DD-WRL-001`; ATT&CK `T1599`, `T1557`, `T1046`.
**Defensive takeaway:** Virtual networks have the same isolation risks as physical ones; inspect flows and test cross-VLAN paths.

### `neteng-9-1-network-engineering-capstone`

**Title:** Network Engineering Capstone — Secure Campus Segmentation · **Track/Level:** neteng / 9 · **Difficulty:** advanced · **Minutes:** 150 · **Points:** 600 · **Prerequisites:** `neteng-1-1-netbox-source-of-truth`, `neteng-2-1-librenms-monitoring`, `neteng-3-1-oxidized-config-backup`, `neteng-4-1-opnsense-segmentation`, `neteng-5-1-packetfence-zero-trust`, `neteng-6-1-openiam-identity-integration`, `neteng-7-1-napalm-network-automation`, `neteng-8-1-openvswitch-mininet`
**Flag:** `OCR{segmented_campus_design_with_drift_nac_and_identity_evidence}`
**Scenario:** Design and defend a small campus network: reconcile NetBox, fix firewall segmentation, enforce NAC quarantine, map identity to network roles, automate a change with NAPALM, and produce a network security report with residual risk.
**Objective:** Combine source of truth, monitoring, segmentation, NAC, identity, and automation into an evidence-backed design review.
**Environment:** `net-sim:8080` combined fixtures from the track labs.
**Tasks:** (1) Reconcile inventory and topology; (2) Fix policy and NAC issues; (3) Apply an automated change safely; (4) Produce report: diagram, findings, changes, residual risk; (5) Recommend one monitoring improvement.
**Hints:** (20m) Start with the topology/source of truth; (60m) Segmentation and NAC findings must include tests; (110m) Report must state one residual risk and owner.
**Test steps:** Python validates report fields (inventory, segmentation fix, NAC, identity, automation, residual risk) → `report_complete`; POST digest → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `config_evidence`, `triage_note`, `control_rationale`. Report questions: what is the intended network path, what evidence proves the gap, and what does the fix leave open?
**Workbook / quiz:** "Network Engineering Capstone": design template; change plan; 5-question concept check.
**Instructor key:** Accepted report reconciles all six layers, cites tests before/after, and names residual risk (flat management VLAN or unowned device).
**Alignment:** competencies `NET-034`, `NET-015`, `NET-008`, `OT-012`, `PROF-010`; NICE `IO-WRL-004`, `IO-WRL-005`, `PD-WRL-004`, `DD-WRL-001`; ATT&CK `T1595`, `T1046`, `T1562.004`, `T1078`.
**Defensive takeaway:** A defensible network is a reconciled source of truth, explicit policy, tested segmentation, and automation with verification.
