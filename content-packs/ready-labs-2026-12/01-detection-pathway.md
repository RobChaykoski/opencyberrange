# Detection-engineering pathway — CTF-format lab content

Source specification: `platform/backend/app/data/detection-pathway.yaml` and
`platform/backend/app/data/detection-datasets/`. Proposed track: `detection`
(slugs follow the catalogue convention). Every lab serves read-only synthetic
datasets from the `sensor` host; no live telemetry, host access, or internet
egress is required.

## `detection-1-1-windows-event-triage`

**Title:** Windows Event Log Triage · **Track/Level:** detection / 1 · **Difficulty:** beginner · **Minutes:** 90 · **Points:** 200 · **Prerequisites:** beginning pathway or equivalent terminal experience
**Flag:** `OCR{correlate_account_4720_then_4672}`
**Scenario:** Trailline's helpdesk reports a suspicious new account on a file server. You are given a 20-minute slice of synthetic Windows Security events from `win-file01.lab.example`. Decide whether the account creation is malicious, which host and source initiated it, and what happened next.
**Objective:** Explain 4624/4625/4688/4720/4672, pivot from the failed-logon cluster to the account and source host, and write a triage note with a decision and confidence.
**Environment:** `sensor:8080` serves `/datasets/windows-security.jsonl` (fields: `EventID`, `TimeCreated`, `TargetUserName`, `SubjectUserName`, `IpAddress`, `LogonType`, `NewProcessName`, `Computer`). Tools: `python3`, `curl`, `jq`-style Python parsing.
**Tasks:**
1. Count events by Event ID and time bucket; find the first account-creation event (4720).
2. Trace `SubjectUserName` and `IpAddress` for that creation and the following privileged logon (4672).
3. Correlate process creation (4688) after the new logon and name the suspicious executable path.
4. Write a triage note: decision (true positive / benign), confidence, and the two events that prove it.
**Hints:** (5m) Start with `awk`/Python counts by `EventID`; (15m) 4720 is the pivot — follow the same account forward in time; (30m) Compare the source IP and logon type across 4624 and 4672; a successful logon alone is not proof of privilege.
**Test steps:**
- `sensor serves windows-security.jsonl` — `curl -fsS http://{target.sensor}:8080/datasets/windows-security.jsonl | wc -l` → expect a count greater than 50.
- `Account-creation cluster is discoverable` — Python filter counts EventID 4720 and prints the new account → expect `svc-backup2`.
- `Privileged logon follows creation` — Python joins 4720 and 4672 on `TargetUserName` and prints `correlated` → expect `correlated`.
- `Submit flag` — `python3 -c "..."` POST to the lab flag endpoint → expect the accepted message.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `artifact`. Report questions: which event proves persistence, what would a false positive look like, which control would have blocked the chain?
**Alignment:** competencies `WIN-005`, `WIN-017`, `TH-003`, `IR-002`; NICE `PD-WRL-001`, `PD-WRL-003`, `IO-WRL-005`; ATT&CK `T1136.001`, `T1078`, `T1069.002`; category `forensics`.
**Workbook / quiz:** chapter "Windows Event Log Triage": 4624 vs 4625 vs 4672 table; triage confidence ladder; 3-question quiz on logon types and account creation.
**Instructor key:** 4720 creates `svc-backup2` from `10.20.4.15`; a 4624 type 3 follows, then 4672 and 4688 showing `C:\Users\Public\upd.exe`. A benign answer explains why a maintenance script would not use a type-3 logon from a workstation IP.
**Defensive takeaway:** Alert on account creation followed by privileged logon from an unexpected host, restrict local administrator rights, and review new service accounts within one business day. Event IDs prove the sequence, not the actor's intent.

## `detection-1-2-sysmon-process-tree`

**Title:** Sysmon Process and Network Telemetry · **Track/Level:** detection / 1 · **Difficulty:** beginner · **Minutes:** 120 · **Points:** 250 · **Prerequisites:** `detection-1-1-windows-event-triage`
**Flag:** `OCR{winword_spawns_powershell_lsass_access}`
**Scenario:** An analyst suspects a malicious document opened on `fin-laptop07.lab.example`. Sysmon events are available for the same window. Reconstruct the process tree, find the outbound connection, and identify the credential-access attempt.
**Objective:** Reconstruct an Office-to-PowerShell process tree from Sysmon Event ID 1, correlate Event ID 3 with DNS/TLS flow names, and identify Event ID 10 LSASS access.
**Environment:** `sensor:8080` serves `/datasets/sysmon.jsonl` and `/datasets/zeek-dns.jsonl`.
**Tasks:**
1. Build parent-child links from Event ID 1; find the `WINWORD.EXE` child chain.
2. Decode the base64 PowerShell command line enough to name the downloaded file.
3. Match Event ID 3 destination IP to a DNS answer in `zeek-dns.jsonl`.
4. Identify Event ID 10 with `TargetImage` ending `lsass.exe` and state why it is credential access.
**Hints:** (5m) Group Event ID 1 by `ParentImage` before reading command lines; (15m) Event ID 3 `DestinationIp` joins to `zeek-dns.jsonl` `answers`; (35m) Event ID 10 `GrantedAccess` `0x1010` is a classic LSASS read mask, but cite the event fields.
**Test steps:**
- `Process-tree dataset loads` — `curl -fsS http://{target.sensor}:8080/datasets/sysmon.jsonl` → expect HTTP 200 and lines > 20.
- `Office child process exists` — Python parent/child scan finds `WINWORD.EXE -> powershell.exe` → expect `office_child`.
- `DNS answer matches network event` — Python join on IP prints a hostname → expect a hostname ending `.lab.example`.
- `LSASS access event exists` — Python filter EventID 10 prints `lsass` and access mask → expect `lsass_access`.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `process_tree`, `query_result`, `triage_note`. Report questions: which parent-child edge is the strongest indicator, what benign explanation exists for an Office child process, and which ASR rule would block it?
**Alignment:** competencies `WIN-017`, `WIN-018`, `TH-004`, `TH-005`; NICE `PD-WRL-001`, `DD-WRL-003`, `PD-WRL-003`; ATT&CK `T1059.001`, `T1204.002`, `T1003.001`; category `forensics`.
**Workbook / quiz:** chapter "Sysmon Process and Network Telemetry": Event ID 1/3/10 field cards; process-tree drawing exercise; 3-question quiz on LSASS access masks and parent spoofing.
**Instructor key:** `WINWORD.EXE` spawns `powershell.exe -enc ...` fetching `sync-update.lab.example/agent.ps1`, then a connection to the same resolved address and an LSASS access event from the same PowerShell PID.
**Defensive takeaway:** Block Office child processes with ASR, enable Script Block Logging, and monitor LSASS opens with non-system callers. Process trees can be spoofed, so corroborate with network and image-load evidence.

## `detection-2-1-sigma-rule-authoring`

**Title:** Sigma Rule Authoring and Review · **Track/Level:** detection / 2 · **Difficulty:** intermediate · **Minutes:** 150 · **Points:** 350 · **Prerequisites:** `detection-1-2-sysmon-process-tree`
**Flag:** `OCR{sigma_rule_matches_negative_test_clean}`
**Scenario:** The detection team needs a maintainable rule for encoded PowerShell launched from Office. Draft a Sigma rule, test it against the synthetic positive event and a benign administrative script, and document false positives.
**Objective:** Translate a behaviour into a Sigma logsource, selection, and condition; test positive and benign events; document false positives and a response recommendation.
**Environment:** `sensor:8080` serves `/sigma/encoded_powershell.yml`, `/datasets/sysmon.jsonl`, and `/datasets/sysmon-benign.jsonl`.
**Tasks:**
1. Write a rule with `logsource: category: process_creation, product: windows`, selection on `Image` and `CommandLine|contains: '-enc'`, and `condition: selection`.
2. Run the local rule validator against both datasets; explain why each match is a true or false positive.
3. Add a filter for signed admin scripts only if the benign event proves it; keep the rule reviewable.
4. State one tuning change and its risk of false negatives.
**Hints:** (10m) Start from the existing `sigma/encoded_powershell.yml` and diff your rule; (30m) A rule that matches everything is not a detection; check the benign event; (60m) False positives belong in the rule description, not in silence.
**Test steps:**
- `Given sigma rule is readable` — `curl -fsS http://{target.sensor}:8080/sigma/encoded_powershell.yml` → expect `title:` and `detection:`.
- `Positive dataset triggers rule selection` — Python matcher on `sysmon.jsonl` prints `match` → expect `match`.
- `Benign event is explained` — Python matcher prints the benign command line and classification → expect `benign_filtered` or documented `benign_match`.
- `Flag endpoint accepts rule digest` — post rule summary hash to `/flag` → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `detection_rule`, `query_result`, `triage_note`. Report questions: what does the rule miss, what should happen on match, and how would you test a change before production?
**Alignment:** competencies `TH-007`, `TH-008`, `PROF-001`, `PROF-003`; NICE `DD-WRL-003`, `DD-WRL-004`, `PD-WRL-001`; ATT&CK `T1059.001`, `T1027`, `T1562.001`; category `detection`.
**Workbook / quiz:** chapter "Sigma Rule Authoring and Review": logsource/selection/condition anatomy; false-positive register; 3-question quiz on rule testing.
**Instructor key:** A good rule matches the encoded Office child in `sysmon.jsonl`, does not silently exclude admin scripts without justification, and carries a ticket-ready description plus false-positive note.
**Defensive takeaway:** Every detection is a hypothesis with a test set. A rule without a benign negative test is an outage waiting to happen; a rule without a response recommendation is only noise.

## `detection-2-2-zeek-dns-tunnel`

**Title:** Zeek Network Evidence · **Track/Level:** detection / 2 · **Difficulty:** intermediate · **Minutes:** 150 · **Points:** 350 · **Prerequisites:** `detection-1-2-sysmon-process-tree`
**Flag:** `OCR{long_txt_label_correlates_to_http_post}`
**Scenario:** A workstation is beaconing to a domain that resolves normally for everyone else, but one label is unusually long and repeated. Use Zeek `conn`, `dns`, and `http` logs to build a baseline and identify the tunnel.
**Objective:** Build a baseline from Zeek conn and DNS logs, identify a long-label TXT query consistent with DNS tunnelling, and correlate the DNS answer, HTTP POST, and host process evidence.
**Environment:** `sensor:8080` serves `zeek-conn.jsonl`, `zeek-dns.jsonl`, `zeek-http.jsonl`, and `sysmon.jsonl`.
**Tasks:**
1. Compute query length and subdomain cardinality per host; find the outlier.
2. Correlate the suspicious `query` with its `answers` and the subsequent HTTP POST `uri` and `host`.
3. Find the host process that initiated the connection in `sysmon.jsonl`.
4. Write a network evidence note: baseline, anomaly, confidence, and a detection rule idea.
**Hints:** (10m) Sort DNS queries by `query` length; a single long label is the lead; (30m) Join `zeek-dns.jsonl` `answers` to `zeek-conn.jsonl` `id.resp_h`; (60m) The HTTP POST path carries the same encoded identifier as the TXT query — compare the strings.
**Test steps:**
- `Zeek DNS dataset loads` — `curl -fsS http://{target.sensor}:8080/datasets/zeek-dns.jsonl` → expect HTTP 200.
- `Longest-label query is discoverable` — Python prints top query length and host → expect top length > 60 and a `.lab.example` host.
- `DNS answer matches HTTP host` — Python join prints `dns_http_linked` → expect `dns_http_linked`.
- `Flag endpoint accepts tunnel identifier` — post the host label to `/flag` → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `artifact`. Report questions: what makes this different from normal TXT use, what part of the exchange would you block first, and what does the capture not prove?
**Alignment:** competencies `NET-029`, `NET-030`, `NET-031`, `TH-003`; NICE `PD-WRL-001`, `IO-WRL-004`, `PD-WRL-004`; ATT&CK `T1071.004`, `T1048.003`, `T1071.001`; category `detection`.
**Workbook / quiz:** chapter "Zeek Network Evidence": conn/DNS/HTTP field map; baseline metric table; 3-question quiz on tunnel indicators.
**Instructor key:** Host `10.20.3.44` queries `<base32>.exfil.lab.example` TXT with 70+ character label; the answer IP is contacted over port 443 and an HTTP POST carries the same base32 label; Sysmon shows PowerShell as the source process.
**Defensive takeaway:** Resolver logging plus Zeek DNS gives the earliest evidence of tunnelling; block at egress with an allowlist, but keep baselines per host because DNS is also a legitimate tool.

## `detection-2-3-suricata-alert-triage`

**Title:** Suricata Alert Triage · **Track/Level:** detection / 2 · **Difficulty:** intermediate · **Minutes:** 120 · **Points:** 300 · **Prerequisites:** `detection-2-2-zeek-dns-tunnel`
**Flag:** `OCR{true_positive_http_encoded_post_noisy_scan}`
**Scenario:** The SOC queue has three Suricata alerts for the same window: an HTTP encoded POST, a broad port scan signature, and a policy notice. Triage each using flow context and endpoint evidence.
**Objective:** Separate a true positive from a noisy signature using context, map an alert to its underlying flow and host evidence, and record disposition, severity, and escalation decision.
**Environment:** `sensor:8080` serves `suricata-eve.jsonl`, `zeek-http.jsonl`, and `sysmon.jsonl`.
**Tasks:**
1. Parse `eve.json` `event_type: alert` entries; list signature, severity, src/dst, and timestamp.
2. Match the HTTP encoded POST alert to the `zeek-http.jsonl` session and a host process.
3. Classify the port-scan signature as true positive, noisy false positive, or test traffic with reasons.
4. Complete a triage ticket: disposition, severity, owner, escalation yes/no, and next evidence.
**Hints:** (10m) Suricata severity is a starting point, not a verdict; (25m) Correlate `flow_id` or the five-tuple with Zeek `uid`; (50m) A scan alert from an authorised vulnerability scanner still needs an owner and ticket.
**Test steps:**
- `Suricata eve dataset loads` — `curl -fsS http://{target.sensor}:8080/datasets/suricata-eve.jsonl` → expect HTTP 200 and JSON lines.
- `Alert with encoded POST exists` — Python prints signature and source IP → expect signature contains `HTTP` and an alert row.
- `Flow join resolves host` — Python joins alert IP to `sysmon` process → expect a process name.
- `Flag endpoint accepts disposition` — post disposition tuple → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `triage_note`, `query_result`, `artifact`. Report questions: which alert is the strongest true positive, what benign explanation could clear the scan alert, and what detection content would reduce noise?
**Alignment:** competencies `SOC-001`, `SOC-002`, `NET-031`, `IR-002`; NICE `PD-WRL-001`, `PD-WRL-003`, `IO-WRL-004`; ATT&CK `T1071.001`, `T1046`, `T1048.003`; category `detection`.
**Workbook / quiz:** chapter "Suricata Alert Triage": alert fields; disposition matrix; 3-question quiz on severity vs confidence.
**Instructor key:** The encoded POST alert is the true positive and maps to PowerShell on `10.20.3.44`; the scan alert is from the authorised scanner `10.20.9.5` and is a benign authorised scan once ticket `SCAN-221` is cited; the policy notice is informational.
**Defensive takeaway:** A signature says "something matched"; a triage decision needs asset criticality, actor identity, and endpoint/network corroboration. Record the disposition even when you close an alert.

## `detection-3-1-kql-hunt`

**Title:** OpenSearch, Elastic, and KQL-Style Hunting · **Track/Level:** detection / 3 · **Difficulty:** intermediate · **Minutes:** 180 · **Points:** 400 · **Prerequisites:** `detection-2-1-sigma-rule-authoring`, `detection-2-3-suricata-alert-triage`
**Flag:** `OCR{kql_hunt_finds_encoded_process_and_dns_tunnel}`
**Scenario:** A hypothesis says an attacker used encoded PowerShell and tunnelled data over DNS. You have ECS-style documents in `opensearch-events.jsonl` and a Sigma rule. Write KQL-style queries to test the hypothesis and translate one Sigma rule.
**Objective:** Write KQL-style queries for process, authentication, DNS, and alert data, translate a Sigma rule into an OpenSearch/Elastic query, and explain index, field, and timestamp assumptions.
**Environment:** `sensor:8080` serves `opensearch-events.jsonl`, `sigma/encoded_powershell.yml`, and `kql-queries.yaml`.
**Tasks:**
1. Write a query for process events where `process.parent.name: winword.exe` within the last 24 hours; record result count.
2. Write a DNS query for long `dns.question.name` labels and sort by count.
3. Translate the Sigma rule `encoded_powershell.yml` into an OpenSearch query string/DLS form.
4. State index name, timestamp field, and timezone assumptions in the hunt note.
**Hints:** (15m) Check field names from one document before writing queries; (45m) ECS uses `event.category`, `process.name`, `dns.question.name`; (90m) A Sigma `selection` maps to a bool `filter` with `match`/`term` clauses, while `condition` maps to `should`/`must`.
**Test steps:**
- `OpenSearch dataset loads` — `curl -fsS http://{target.sensor}:8080/datasets/opensearch-events.jsonl` → expect HTTP 200.
- `KQL query fixture returns expected hits` — Python executes `scripts` fixture validation → expect process hits > 0.
- `Sigma translation passes field checks` — Python validates translated query references existing fields → expect `fields_ok`.
- `Flag endpoint accepts hunt summary` — post result tuple → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `detection_rule`, `triage_note`, `artifact`. Report questions: which query yielded the strongest evidence, what assumption could make the query miss the event, and how would you schedule the hunt?
**Alignment:** competencies `SIEM-001`, `SIEM-002`, `SIEM-003`, `TH-003`; NICE `DD-WRL-003`, `DD-WRL-005`, `PD-WRL-001`; ATT&CK `T1059.001`, `T1071.004`, `T1027`; category `detection`.
**Workbook / quiz:** chapter "KQL-Style Hunting": ECS field cheat sheet; Sigma-to-query translation table; 3-question quiz on index/time assumptions.
**Instructor key:** Process query returns the `WINWORD.EXE -> powershell.exe` chain; DNS query finds the long label host from `detection-2-2`; translation keeps `Image` and `CommandLine` equivalents and documents that field names are lowercase ECS projections.
**Defensive takeaway:** A query is only as good as its data contract. Record index, timestamp, and field mappings with every hunt so another analyst can reproduce the result.

## `detection-3-2-multi-stage-hunt`

**Title:** Capstone — Multi-Stage Intrusion Hunt · **Track/Level:** detection / 3 · **Difficulty:** advanced · **Minutes:** 240 · **Points:** 600 · **Prerequisites:** `detection-1-1-windows-event-triage`, `detection-1-2-sysmon-process-tree`, `detection-2-1-sigma-rule-authoring`, `detection-2-2-zeek-dns-tunnel`, `detection-2-3-suricata-alert-triage`, `detection-3-1-kql-hunt`
**Flag:** `OCR{full_kill_chain_timeline_and_containment_note}`
**Scenario:** Trailline's SOC has one week of synthetic telemetry across Windows Security, Sysmon, Zeek, Suricata, and OpenSearch after a suspected intrusion. Build a hypothesis, select the minimum telemetry, and produce one timeline, a detection rule, and an incident note for the response lead.
**Objective:** Correlate Windows, Sysmon, Zeek, Suricata, and SIEM evidence into one timeline; write a detection rule and an incident note with containment and recovery recommendations.
**Environment:** `sensor:8080` serves all datasets under `/datasets/` and a read-only hunt workspace API `/hunt/notes` (the learner's note is stored only in the session).
**Tasks:**
1. State a hypothesis and the telemetry you will not collect (privacy minimisation).
2. Build a single timeline: initial access, execution, discovery, credential access, exfiltration attempt, response.
3. Cite one event from each data source; explain any gap in the chain.
4. Write a Sigma or KQL rule for the earliest reliable behaviour with false-positive notes.
5. Write an incident note: severity, scope, containment first action, recovery check, and residual risk.
**Hints:** (20m) Start at the earliest DNS or authentication anomaly, not the loudest alert; (60m) The timeline must show timestamps in UTC and cite `source:event_id`; (120m) Do not include every event — justify why the chosen minimum telemetry answers the question.
**Test steps:**
- `All five telemetry sources are available` — Python fetches each dataset and prints counts → expect five sources with count > 0.
- `Timeline references each source` — Python checks note text for dataset keys → expect `all_sources_cited`.
- `Detection rule validation` — Python checks rule contains logsource, selection, condition, false-positives → expect `rule_valid`.
- `Flag endpoint accepts final report digest` — post report digest → expect accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `detection_rule`, `triage_note`, `artifact`; capstone rubric weights timeline 40%, rule 20%, incident note 30%, assumptions 10%. Report questions: what evidence would change your conclusion, what did you choose not to collect and why, and which containment could disrupt the business?
**Alignment:** competencies `TH-001`, `TH-005`, `IR-001`, `IR-003`, `PROF-010`; NICE `PD-WRL-001`, `PD-WRL-003`, `DD-WRL-004`, `IO-WRL-004`; ATT&CK `T1059.001`, `T1071.004`, `T1003.001`, `T1048.003`, `T1562.001`; category `detection`.
**Workbook / quiz:** chapter "Multi-Stage Intrusion Hunt": incident note template; timeline table; 5-question capstone concept check (not a multiple-choice grade).
**Instructor key:** The chain is the same synthetic intrusion from `detection-1-2` and `detection-2-2` extended with a discovery step and a blocked exfiltration; the accepted minimum timeline has six events (initial document open, PowerShell, discovery command, DNS tunnel query, HTTP POST, containment action). The strongest rule targets Office child process plus encoded command; a broader PowerShell rule is acceptable with documented tuning.
**Defensive takeaway:** A hunt is judged by the decision it supports and the evidence it can defend, not by how many alerts it reads. Containment without scope and recovery criteria is guesswork.
