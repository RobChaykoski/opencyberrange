# Learning outcomes evidence matrix

Baseline: `v5.65.90` (25 December 2026). The seven labs below are public
catalogue labs with workbook pages, tester manifests, and reviewed competency
contracts. Each contract lists four evidence types with weights: flag (35%),
validation steps (35%), analyst answer (20%), and submitted artifact (10%).

NICE codes are from the generated NICE 2.2.0 mapping and are marked
**provisional** in the repository data. Bloom levels below are **proposed**
reviewer labels, not stored platform fields.

## 1. RangeBox First Steps — fundamentals

- **Lab:** `beginning-cybersecurity-1-1-rangebox-first-steps` · beginner · 20 min · public
- **Workbook:** [Workbook/CH_BC01_RangeBox_Foundations/01_First_Steps.md](../Workbook/CH_BC01_RangeBox_Foundations/01_First_Steps.md)
- **Prerequisites:** none
- **Learning outcomes:** launch a RangeBox desktop and open a terminal; run
  `pwd`, `ls`, `whoami`, and `curl`; read a plain-text response from a practice
  web server; explain what a command prompt is and why it is useful.
- **Competencies:** PROF-001 (0.4), PROF-004 (0.35), PROF-007 (0.25)
- **NICE (provisional):** knowledge K0717, K0716, K0742; skills S0425, S0572, S0077
- **Bloom (proposed):** Remember / Understand / Apply
- **Evidence:** flag + tester validation steps + workbook analyst answer + artifact
- **Success criteria:** all tester manifest steps pass, the graded flag matches,
  and the workbook analysis answer explains the observed command output.

## 2. The Internet's Phone Book: DNS Records — network security

- **Lab:** `network-0-2-dns-basics` · beginner · 25 min · public
- **Workbook:** [Workbook/CH_N0_Network_Foundations/02_DNS_Basics.md](../Workbook/CH_N0_Network_Foundations/02_DNS_Basics.md)
- **Prerequisites:** `network-0-1-ping-basics`
- **Learning outcomes:** explain domain names versus IP addresses; query A,
  CNAME, MX, and TXT records; read TTL and explain caching; explain why DNS is a
  trust boundary and is not encrypted by default.
- **Competencies:** NET-021 (0.5), NET-011 (0.25), NET-033 (0.25)
- **NICE (provisional):** knowledge K0717, K0781, K0848; skills S0425, S0077, S0156
- **Bloom (proposed):** Understand / Apply / Analyze
- **Evidence:** flag (session-rotated via replace mode) + tester validation steps
  + analyst answer + artifact; contract reliability is rated high in the repository.
- **Success criteria:** DNS records are queried and explained; the analysis answer
  distinguishes name resolution from reachability and names the evidence.

## 3. Tracking Portal SQL Injection to Database RCE — web application security

- **Lab:** `web-3-4-postgres-injection-to-rce` · advanced · 75 min · public
- **Workbook:** [Workbook/CH_WEB03_Advanced_Exploitation/04_Postgres_Injection_To_RCE.md](../Workbook/CH_WEB03_Advanced_Exploitation/04_Postgres_Injection_To_RCE.md)
- **Prerequisites:** `web-3-2-sql-injection-to-shell`
- **Learning outcomes:** confirm boolean-based SQL injection; extract database
  metadata with UNION SELECT; execute an OS command via `COPY FROM PROGRAM`;
  retrieve output through a scratch table; recommend parameterized queries,
  least-privilege roles, and detection rules.
- **Competencies:** WEB-009 (0.4), WEB-013 (0.3), WEB-014 (0.2), WEB-017 (0.1)
- **NICE (provisional):** knowledge K0744, K0716, K0742; skills S0572, S0574, S0675
- **Bloom (proposed):** Apply / Analyze / Evaluate
- **Evidence:** flag + tester validation steps + analyst answer + artifact
- **Success criteria:** injection is confirmed from an observable response and
  remediation/detection recommendations are included in the written evidence.

## 4. Live Linux Memory Acquisition — digital forensics

- **Lab:** `forensics-3-1-live-linux-memory` · intermediate · 120 min · public
- **Workbook:** [Workbook/CH_FOR03_Live_Memory/01_Live_Linux_Memory.md](../Workbook/CH_FOR03_Live_Memory/01_Live_Linux_Memory.md)
- **Prerequisites:** `forensics-1-1-windows-memory-volatility`
- **Learning outcomes:** acquire volatile memory with AVML; verify the image and
  record its hash; transfer the image; identify the live process and environment
  with Volatility and strings; explain why volatile evidence is collected before
  shutdown.
- **Competencies:** FOR-001 (0.4), FOR-002 (0.3), FOR-005 (0.2), FOR-011 (0.1)
- **NICE (provisional):** knowledge K0717, K0802, K0854; skills S0077, S0470, S0475
- **Bloom (proposed):** Apply / Analyze / Evaluate
- **Evidence:** flag + tester validation steps + analyst answer + artifact
- **Success criteria:** acquisition and hash evidence are recorded and the
  analysis explains the order-of-volatility decision.

## 5. The Researcher's Mirror — OSINT

- **Lab:** `osint-1-4-researcher-self-audit` · beginner · 45 min · public
- **Workbook:** [Workbook/CH_OSINT01_OSINT_Foundations/06_Researcher_Self_Audit.md](../Workbook/CH_OSINT01_OSINT_Foundations/06_Researcher_Self_Audit.md)
- **Prerequisites:** `osint-1-1-public-footprint`, `osint-1-2-image-intelligence`, `osint-1-3-exif-metadata`
- **Learning outcomes:** search a name, handle, and email as an outsider;
  compare profiles with breach and metadata records; separate necessary contact
  details from correlating identifiers; write a finding with action, owner, and
  verification step; recover the flag from the review ticket.
- **Competencies:** OSINT-001 (0.4), OSINT-002 (0.3), OSINT-003 (0.2), OSINT-005 (0.1)
- **NICE (provisional):** knowledge K0480, K0655; skills S0512, S0514, S0579
- **Bloom (proposed):** Understand / Analyze / Create
- **Evidence:** flag + tester validation steps + analyst answer + artifact
- **Success criteria:** the finding is actionable, scoped, and supported by the
  evidence collected from the synthetic mirror.

## 6. Prompt Injection Basics — AI security

- **Lab:** `ai-1-1-prompt-injection-basics` · beginner · 35 min · public
- **Workbook:** [Workbook/CH_AI01_AI_Foundations/01_Prompt_Injection_Basics.md](../Workbook/CH_AI01_AI_Foundations/01_Prompt_Injection_Basics.md)
- **Prerequisites:** none
- **Learning outcomes:** identify where an LLM assistant keeps hidden
  instructions; recognise a direct prompt-injection attempt; use instruction
  override language to expose the confidential note.
- **Competencies:** AI-001 (0.4), AI-002 (0.3), AI-003 (0.2), AI-004 (0.1)
- **NICE (provisional):** knowledge K0744, K0751, K0752; skills S0466, S0574, S0509
- **Bloom (proposed):** Understand / Apply
- **Evidence:** flag + tester validation steps + analyst answer + artifact
- **Success criteria:** the learner explains why the override worked and names a
  mitigation (instruction hierarchy, input/output filtering, least privilege).

## 7. Host Evasion and Credential Theft Telemetry Triage — defensive detection

- **Lab:** `windows-11-10-host-evasion-detection` · advanced · 85 min · public
- **Workbook:** [Workbook/CH_WIN11_AD_Pathway/10_Host_Evasion_Detection.md](../Workbook/CH_WIN11_AD_Pathway/10_Host_Evasion_Detection.md)
- **Prerequisites:** `windows-11-7-dcsync-tickets`
- **Learning outcomes:** correlate Sysmon, PowerShell, Defender, and Security
  events into a timeline; identify renamed tools, exclusions, LSASS/hive dumps,
  and NTDS IFM copies; detect Kerberoasting, DCSync, admin-share mounts, WinRM,
  and SYSVOL cpassword searches; write Sigma or KQL rules; recommend controls.
- **Competencies:** FOR-001 (0.4), FOR-005 (0.3), FOR-006 (0.2), FOR-007 (0.1)
- **NICE (provisional):** see `platform/backend/app/data/nice/lab-mappings.yaml`
  (generated mapping; review status provisional)
- **Bloom (proposed):** Analyze / Evaluate / Create
- **Evidence:** flag + tester validation steps + analyst answer + artifact
- **Success criteria:** detection rules cover at least two observed techniques
  and the recommendation links evidence to an earlier detection or prevention.

## How to verify a demonstration lab

```bash
python scripts/validate-lab.py platform/labs/<Track>/<slug>/
python scripts/lab_qa.py --static
python scripts/lab_harness.py --lab <slug> --runs 1
```

Static checks are part of CI. The live harness requires a Docker host with lab
images available; its results should be recorded before a judged demo rather
than assumed from this matrix.
