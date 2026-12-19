# Curriculum review backlog

Pilot reviews of the malware and OT labs, and the changes they imply. This page
exists so the feedback is tracked in the repository instead of a chat thread.

Status: **intake**. No item here is a release blocker; the platform item is a
prerequisite for the assessment changes. The **order of work** is now in
[`CURRICULUM-REVISION-PLAN.md`](CURRICULUM-REVISION-PLAN.md), which prioritises
by risk to learning validity rather than by score.

## Progress

- **2026-11-28 - Metadata corrections.** Suricata live detection now maps
  T1190/T1059 instead of T1110; Trailline T1552 mappings cover the data-breach
  and recovery-controls detections; S7comm is 60 minutes, SSH basic login 20, and
  Trailline 90.
- **2026-11-28 - Answer-key hints removed.** The capstone, both midterms, the
  practice final, and the guided labs no longer print the password, passphrase,
  payload, path, or command. Each keeps a process hint that names the phase and
  the evidence to record.
- **2026-12-07 - Nine-lab review batch (Trailline + Metasploit track).** Applied
  the review findings to `web-3-3-full-web-to-root` and
  `metasploit-1-1` through `metasploit-2-4`:
  - `web-3-3` now enforces its own story: `x-ocr-enforce-topology`, `tier-db` and
    `tier-proc`, an app-tier foothold (support diagnostics command injection),
    and test steps that pivot through the web host. The direct
    attacker-to-database and attacker-to-processing-server edges are gone.
  - The Metasploit target forwards Java RMI (1099) and verifies every flag
    profile after injection, failing the container when the flag is not where
    the profile promises.
  - The manifest generator no longer turns a negative probe into an
    `expected_services` entry, and now parses every `nc` in a compound command.
  - The self-echo flag steps in all eight Metasploit labs were replaced with
    assertions on the profile's real location (`mysql` read, loopback read, root
    read) plus a scheduled-task availability check in 2.4.
  - The `web` profile keeps the flag off a predictable path; 1.1 and 1.2 now
    require web-root enumeration.
  - Hint ladders, outcomes, report questions, defensive content, `tools`, and
    `learning_concepts` were corrected across the batch. `web-3-3` gained
    privilege-escalation and chain outcomes; 1.2 gained service prioritisation.
- **Open:** findings grading per lab (waiting on the pilot), platform topology
  enforcement phase 2 (contract and audit are in; `web-3-3` is now converted, 17
  claims across the remaining labs are unenforced), and assessment
  differentiation (needs a curriculum decision). The nine revised labs still
  need a live walkthrough before their difficulty evidence moves off
  provisional.

## The systemic finding

Every reviewed lab is strong on scenario and workflow, and every one has the
same weakness: **the automated tests grade the artifact, not the method.**
`strings`, a scripted XOR, or a grep can produce the marker; the tests prove
the sample is solvable, not that the learner reasoned. The metadata already
lists `timeline`, `interpretation`, and `report`; nothing collects or grades
them.

### Platform prerequisite

Add a lab submission object so completion can require a graded artifact:

- notebook entry: finding, evidence, confidence, alternative explanation,
  recommended response;
- timeline, detection rule, and ATT&CK mapping as first-class fields when the
  lab requires them;
- an instructor rubric per evidence type;
- label automated tests as "sample solvable", not "learner assessed".

One feature, adopted by every lab below. Until it exists, per-lab encoding
changes only raise the scripting bar.

## Reviews

| Lab | Score | Strength | Gap | Action |
|---|---|---|---|---|
| `malware-1-1-eicar-triage` (Trailline) | 8.9 | Evidence handling, EICAR safety | Linear walkthrough; flag-only grading | Decoy attachment, mail-gateway/proxy logs, incident ticket, timeline, IOC table |
| `malware-1-2-strings-static-analysis` | — | Static indicators | Not reviewed in this batch | — |
| `malware-1-3-ghidra-static-reversing` (Trailline) | 8.9 | Ghidra introduction, runtime vs. strings | Tests XOR the binary; no function-level evidence | Require function names, XOR key, call-path explanation, XREF question |
| `malware-1-4-c2-pcap-wireshark` (Trailline) | 9.1 | DFIR reconstruction, TLS noise | `strings` yields URI and flag | Base64 payload in JSON, stream reassembly, timeline, detection rule |
| `malware-1-5-inetsim-c2-detection` (Trailline) | 9.3 | Live capture, INetSim, tap topology | `strings` shortcut; reasoning unmeasured | Beacon characterisation, detection content, baseline question, timeline |
| `malware-1-6-email-attachment-analysis` (Trailline) | 9.4 | Multi-source correlation, MIME | SPF/DKIM/DMARC not assessed; no verdict | Analyst verdict schema, auth table, mail-gateway controls, user impact |
| `malware-1-7-embedded-js-worddoc-inetsim` (Trailline) | 9.6 | Document → JS → DNS → HTTP → tap evidence chain; DOCX internals | `strings` bypass; beacon reasoning and timeline unmeasured | IOC report, detection rule, ATT&CK reasoning; **model lab for future content** |
| `malware-2-1-pe-header-analysis` (Trailline) | 9.3 | PE fundamentals, import semantics | Entry point unassessed; timestamp extraction only | Entry-point test (`0x1000`), timestamp interpretation, YARA rule, risk scoring |
| `malware-2-2-yara-fundamentals` | 8.7 | YARA scope, honest limits | No investigation; exact match only | Partial-match decoys, second rule, `$a and $b`; treat as the detection-engineering entry, not malware analysis |
| `malware-2-3-yara-incident-triage` | 9.3 | Match → log correlation; detections are leads | One file, one log entry; timeline unmeasured | Multiple matching events, a false lead, timeline correlation, analyst evidence note |
| `forensics-1-1-windows-memory-volatility` | 9.5 | Realistic acquisition scenario; Volatility workflow; analyst finding already required | Flag recoverable; `pslist` informational; timeline unmeasured | Justify a suspicious process, add netscan/cmdline as progression, mini incident report (OS/evidence/observation/artifact/confidence/recommendation) |
| `forensics-2-1-voip-call-reconstruction` | 9.2 | SIP/SDP/RTP reconstruction; audio-free transcript path | Token in the SIP subject; `strings` bypass; timeline and SIP metadata unmeasured | Move the token into the spoken message (transcript stays the accessibility path), call timeline, Call-ID/From/To/User-Agent/codec/duration table, privacy question |
| `forensics-2-2-topology-forensics-guided` | 9.1 | Link vs management address; reproducible path documentation | Single path, no ambiguity; timeline unmeasured | Second service so only one path carries the token, discovery timeline, analyst path-record table |
| `forensics-2-3-topology-forensics-independent` | 9.4 | Decoy service forces verification; report required | Decoy is labelled in its status output | Make both services plausible (`records-01`/`records-02`), evidence-chain table, competing paths as a Level 3 |
| `forensics-3-1-live-linux-memory` | 9.7 | Acquisition before analysis; AVML; chain of custody | Hints reveal `strings`; Volatility underused; no process attribution | Require the PID that owned the environment, a second secret (`API_TOKEN`), and an acquisition timeline (access/AVML/hash/transfer/analyse) |
| `linux-1-1-ssh-service-detection` | 7.8 | Nmap/SSH fundamentals for absolute beginners | Command → flag; no analysis; one service | Asset-inventory table, version/vulnerability assessment, multiple services, SOC 2 control recommendations; legacy refresh |
| `linux-1-2-multi-service-discovery` | 8.6 | Split flag across FTP/HTTP; service interaction; anonymous-FTP realism | Tool-focused; SOC 2 context unused; every service matters | Grid the asset inventory, add a decoy service, rank remediation (anonymous FTP first) with justification |
| `linux-1-3-service-interaction` | 8.2 | Protocol-aware enumeration; banner limitations | Overlaps 1-2; flag sits in the FTP banner | Banner supplies context (org, contact, software) and the flag moves behind anonymous access; require anonymous-access risk and an inventory row; fold into 1-2 or re-scope as the asset-assessment lab |
| `linux-1-4-non-standard-port-discovery` | 9.0 | HTTP → SSH dependency; port ≠ service; obscurity lesson | Credentials published on the page; no decoy; inventory not graded | Publish a note and require derivation, add a decoy 8080, grade the inventory and the "port change is not a control" risk answer |
| `linux-1-5-nse-script-enumeration` | 9.1 | NSE configuration intelligence; auth methods and host keys | Ends in flag retrieval; findings are not assessed | Require an SSH configuration assessment (password auth, key types/sizes, algorithms), recommendations, and documented host-key fingerprints; flag stays the solvability check |
| `linux-1-6-version-vulnerability-identification` | 9.2 | Version → CVE → risk workflow; vsftpd 2.3.4 example | Teaches research, grades enumeration; no CVSS or remediation | Require a vulnerability record (service/version/CVE/severity/CVSS/impact/fix), a `searchsploit` step, and an escalation rationale |
| `linux-1-7-network-discovery` | 9.0 | Trailline engagement framing; multi-service correlation | Three tokens instead of intelligence; inventory not graded | Require an attack-surface inventory (service/port/information exposed/risk), prioritise anonymous FTP, add a decoy 8080, grade the "what could an attacker learn" answer |
| `linux-1-8-service-triage` | 9.5 | Multi-host decoy triage; validation before interaction | Decoys identified by branding; triage conclusions not graded | Require a host triage table (host/assessment/evidence), make all hosts plausible, and grade the inventory and interpretation |
| `linux-2-1-ssh-basic-login` | 8.8 | Authenticated access; MOTD information disclosure | 120-minute estimate for a 10-minute task; flag is the MOTD string; disclosure not assessed | Cut the unused theory, set ~20 minutes, grade the MOTD inventory (host/OS/kernel/contact/risk) and the "what should be removed" remediation |
| `linux-2-3-ssh-file-discovery` | 9.4 | Access-to-impact transition; duplicated secrets; realistic findings | Final hint is a walkthrough; findings not graded | Make hints discovery-oriented, grade the findings table (credential/API key/backup/debug/risk), data classification, and the attack path |
| `linux-2-4-ssh-command-execution` | 9.1 | Runtime evidence: env vars, admin scripts, infrastructure discovery; sudo shown | Grades `env | grep OCR`; sudo and findings not assessed | Grade the findings table (deployment key, sudo, infrastructure disclosure), an infrastructure map, and the highest-risk-artifact rationale |
| `linux-2-5-ssh-history-analysis` | 9.8 | Multi-source secret leakage; attack-path realism; professional tradecraft | One `cat` of history reveals nearly everything; findings not graded | Grade the findings table and prioritisation (root DB creds vs GitHub PAT), add a developer-activity timeline, and stagger the exposure |
| `linux-2-6-ssh-privilege-escalation` | 9.8 | NOPASSWD cat/ls misevaluation; shadow, root key, and backup exposure; realistic misconfiguration | Ends at `sudo cat /root/flag.txt` — abuse, not escalation; findings not graded | Require the privilege report and impact ranking, ATT&CK mapping; either require a root shell (GTFOBins path) to match the title or rename to privilege abuse |
| `linux-2-7-smb-share-enumeration` | 9.3 | Anonymous share → leaked service credentials → access expansion; law-firm context | Stops at tokens; no share inventory or finding statement | Require a share inventory (share/access/contents), a one-sentence finding, a risk table, and a decoy share |
| `linux-2-8-snmp-community-strings` | 8.9 | SNMP in an OT context; public community-string anti-pattern | Token container; only `sysDescr`/`sysLocation`/`sysContact`; generic defences | Expose richer MIB data (interfaces/VLANs, versions, asset ID), grade the inventory and risk table, add an SNMPv2c vs v3 comparison, and OT-specific controls |
| `linux-2-10-snmp-breadcrumb-trail` | 9.5 | Community breadcrumb → leaked credentials → SSH; chained discovery | Linear path; findings and chain not graded | Require the finding table and an attack-chain narrative; scenario-specific controls (v3, ACLs, dedicated management network, no secrets in MIB) |
| `linux-3-2-password-hash-cracking` | 9.4 | Operational root cause: world-readable shadow backup + weak/reused password | Hint reveals the password; tests log in directly; John/Hashcat not assessed | Require a credential-exposure report, password-weakness analysis, and the attack path; grade the cracking step, not the login |
| `linux-3-3-suid-maze` | 9.6 | SUID triage with decoys; GTFOBins research; realistic `find` case | Final hint names the binary and the command | Withhold the solution hint, require a SUID table (binary/legitimate/suspicious/exploitable), the GTFOBins method, and the `find` vs `passwd` risk rationale |
| `linux-4-1-credential-pivot-attack` | 9.7 | Credentials as the pivot; app credentials = infrastructure credentials | DB server is directly reachable, so there is no pivot; hints reveal `.env` and the credentials | Bind the DB to an internal network reachable only from the web host, keep hints discovery-oriented, and grade the attack chain plus findings |
| `linux-4-3-three-hop-pivot` | 9.9 | Three trust boundaries; password → config secret → API key; topology enforces pivoting | Final hint reveals endpoint, header, port, and token format; impact not graded | Withhold the prescriptive hint, require the chain report and architecture findings, and add a detection question (SSH, config-access, API-gateway logs) |
| `linux-4-4-encrypted-exfiltration` | 9.3 | Base64/GPG/hex concealment; passphrase in history; `encoded ≠ encrypted` | No exfiltration despite the title and T1041; final hint gives the commands | Rename to data-concealment analysis or add a real packaging/transfer stage; withhold the hint; grade the protection-type classification and findings |
| `linux-5-4-suricata-live-detection` | 9.8 | Live attack traffic; write, reload, and validate Suricata rules; eve.json + nginx correlation | Final hint provides the rules; ATT&CK maps to T1110 (brute force) instead of SQLi/CMDi | Withhold the rules, add benign near-matches for tuning, require rule justification and a Sigma/Splunk translation, and correct the ATT&CK mapping (T1190/T1059) |
| `linux-5-5-capstone-ctf` | 9.8 | IDOR entry, three-tier chain, full engagement | Topology allows direct attacker access to app/DB; SUID python is trivial; hint 3 solves the chain | Enforce web → app → DB reachability, replace the SUID python step with a researched escalation, and require a full findings report and attack-path reasoning |
| `linux-5-6-brute-force-detection` | 9.7 | Live credential attack; Suricata + nginx correlation; correct T1110 mapping | Hint 3 supplies the rules; attack traffic is too clean | Withhold the rules, add benign login noise and decoy parameters, require a timeline, IOC table, and rule-quality/false-positive note |
| `linux-5-7-black-box-ctf` | 9.4 | Four hosts, four investigation styles; multi-host chain | Not black box: no enforced pivots, one path, hints reveal the chain | Enforce Alpha → Bravo → Charlie → Delta reachability, require the findings report, add an alternate path, and ask how each stage would be detected |
| `linux-9-1-meridian-data-breach-assessment` | 9.4 | Breach validation: backup exposure → credentials → limited DB access → compliance finding | Topology allows direct DB access; 60-minute estimate is optimistic | Force web → DB reachability, raise the estimate to 90, and require the breach report, impact analysis, timeline, and backup-lifecycle controls |
| `linux-9-2-cryptovault-recovery-operation` | 9.6 | Passphrase reconstructed from history, policy, and HR records — not cracked; recovery-as-security | Final hint gives the passphrase and the OpenSSL command; ATT&CK T1021 does not fit | Withhold the hint, require the recovery report, add competing archives, and replace the mapping with the recovery controls (policy, escrow, key management) |
| `linux-midterm-2-full-penetration-test` | 9.5 | Command-injection entry; coherent five-stage path; per-stage validation | Direct attacker → core contradicts the story; hints are an answer key for an exam; reuses the SUID `find` path | Remove attacker → core, disable hints in exam mode, vary the escalation, and require findings, remediation, and detection mapping |
| `linux-midterm-3-blind-penetration-test` | 9.7 | Directory traversal → config exposure → credentials → pivot; realistic info-disclosure entry | Direct attacker → backend removes the pivot; reuses SUID `find`; "blind" overclaims; hints are an answer key | Force web → backend reachability, vary the escalation (sudo/cron/capability), rename to limited-knowledge assessment, and require the pentest report |
| `linux-final-1-branch-office-practice` | 9.3 | Exam rehearsal across SNMP/SMB/web; repetition builds confidence | SQLi is a one-line bypass; hints contradict closed-book | Grade the findings/report, deepen the web phase (discovery → parameter → SQLi), and keep hints off in exam mode |
| `linux-final-2-clinic-final` | 9.6 | No workbook or hints; independent execution; PHI impact | Nearly identical to the practice exam; SQLi remains a one-line bypass | Differentiate the exam from the practice lab, add decoy shares/directories, deepen the web phase, and grade the findings report |
| `linux-final-3-architecture-mock` | 9.2 | Reordered token sequence defeats position memorisation | Third repetition of SNMP → SMB → SQLi; same bypass; SNMP is one field | Assign distinct required paths per assessment (or retire one), deepen SNMP (multiple OIDs, misleading values), and grade findings with a weighted rubric |
| `ot-2-1-s7comm-register-access` (Trailline) | — | S7/DB read workflow | 2 checks; 45 min is low; hints give commands | 10 checks, 60 min, staged hints, notebook artifacts |
| `ot-3-1-ics-pcap-forensics` | — | TRITON/IEC-104/GOOSE breadth | Flag in analyst env; tests prove mechanics only | Flag removed from container (done), notebook/timeline/detection/ATT&CK requirements (done), staged walkthroughs (platform) |

## Assessment sequencing

Three assessment labs now share one chain: `linux-final-1-branch-office-practice`,
`linux-final-2-clinic-final`, and `linux-final-3-architecture-mock` all require
SNMP → SMB → SQLi with the same one-line bypass. Reordering the token sequence
is not differentiation; it tests memory of the order rather than transfer.

Proposal: give each assessment a distinct required path — for example:

- practice: SNMP → SMB → SQLi (the taught baseline);
- final: web discovery → credentials → NSE or history analysis;
- mock: a decoy-heavy, multi-path engagement with a weighted rubric.

If differentiation is not possible, retire one of the three rather than ship a
third variation of the same exercise.

## Findings to labs

Every security finding in this repository should be able to become a lab. The
loop is: find the defect, write the lab that recreates the misconception, use
the fix as the debrief. A lab written from a real finding teaches judgment
rather than a command sequence.

Template for a findings-derived lab:

| Element | Rule |
|---|---|
| Scenario | A believable operational mistake, not a puzzle |
| Artifact | The vulnerable config, binary, backup, status code, or secret |
| Intended path | Evidence → hypothesis → validation |
| Decoy | One plausible thing that does not work, so judgment matters |
| Debrief | The control that prevents it and the signal that detects it |
| Grade | Findings and chain, not only the flag |

### Proposed: HTTP status-code trust (`web-1-x-http-status-trust`)

From the 403/404 walkthrough. Teaches that a status code is a routing hint, not
a security boundary.

- `/secret-panel` → 403 from a header check that trusts `X-Forwarded-For`; the
  correct control is to derive the client from the proxy connection, not the
  header.
- `/api/v1/user` → 404 on GET, 200 on `/api/v1/user/1`; a 404 can mean "wrong
  method or shape", not "absent".
- `/api/v1/admin` → 403 for every variant: the decoy, so fuzzing alone fails.
- Flag behind the correct record; the report asks which status code lied and
  why, plus the proxy rule and the deny-by-default control.

### Other candidates from the register

- Backup exposure and weak service credentials (from `linux-9-1`).
- Flag shipped in a container environment (from the pcap lab review).
- Tenant-boundary confusion (from the submission-object work).
- Trusting `X-Forwarded-For` in logs (from the rate-limit middleware).

## Per-lab verdict schema (email lab)

When the submission object lands, the email lab requires:

| Field | Expected |
|---|---|
| Displayed sender | `billing@trailline-invoices.com` |
| Envelope sender | differs from the displayed domain |
| Reply-To | `it-support@trailline-retail.co` (lookalike) |
| SPF / DKIM / DMARC | fail / pass / fail, alignment failed |
| Attachment | `.doc` that is HTML with JScript |
| Verdict | phishing, high confidence |
| Controls | DMARC enforcement, attachment sandboxing, user reporting |
| User impact | script execution, staging, follow-on payload |

## Order of work

1. Platform submission object and rubric label for automated tests.
2. Email lab verdict schema; Ghidra function/XREF evidence; C2 base64 payload.
3. EICAR decoy/logs/ticket; PE entry-point and timestamp questions.
4. S7 QA expansion and staged hints.
5. YARA false-positive decoys, second rule, and boolean condition; assess whether
   it should seed a detection-engineering track rather than stay under malware.
6. Staged walkthroughs (unlock hints after evidence) as a platform feature.
