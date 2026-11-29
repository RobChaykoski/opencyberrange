# Curriculum revision plan

Status: **approved order of work**. This page supersedes the per-lab ordering in
`CURRICULUM-REVIEW-BACKLOG.md`; the backlog remains the review evidence.

Selection principle: **prioritise by risk to learning validity**, not by which
lab scored lowest. The first ten address repeated assessment patterns,
topology contradictions, incorrect technique mappings, and early-track habits
that propagate into later labs.

## Order of work

| Priority | Lab | Main reason | Effort |
|---:|---|---|---|
| 1 | Pinecrest Family Practice - Final Exam | Final validity and excessive repetition | 5-8 days |
| 2 | Kestrel Architecture Studio - Mock Final | Repeats the same assessment pattern | 4-6 days |
| 3 | Apex Meridian Group - Blind Penetration Test | Topology invalidates pivoting | 3-5 days |
| 4 | Nexus Dynamics - Full Penetration Test (Midterm) | Topology and exam-integrity problems | 3-5 days |
| 5 | Zenith Global - Capstone CTF | Internal tiers directly reachable | 5-7 days |
| 6 | Titan Global Industries - Black Box CTF | Not truly black-box or segmented | 5-8 days |
| 7 | Blackrock Dynamics - Hash Relay | Incorrect naming and technique mapping | 1-3 days |
| 8 | Obsidian Analytics - Encrypted Exfiltration | Title/mapping do not match activity | 2-5 days |
| 9 | Service Interaction | Duplicative and regressive progression | 2-4 days |
| 10 | SSH Service Detection | Establishes flag-first behaviour at entry | 2-3 days |

Total: **32-54 focused development days**, roughly 8-12 weeks for one developer
with testing and learner pilots.

## Delivery groups

**Release blocker - complete before calling the Linux pathway
assessment-ready:** priorities 1-6. These protect the credibility of graded
assessments.

**Curriculum integrity - immediately after:** priorities 7-10. These correct
conceptual accuracy, progression, and the habits established at the start of the
pathway.

## Platform prerequisite

Priorities 1-6 all require **enforced topology**: the story says a tier is
unreachable, and the runtime must agree. The contract, audit, and tier-network
mechanism exist (`scripts/check-lab-topology.py`,
`docs/PLATFORM-TOPOLOGY-ENFORCEMENT.md`) and were verified on development with
the real three-hop images. Phase 2 - converting the labs and pivoting their
harness steps - is the shared blocker and should be done once, not six times.

Also required by the acceptance criteria: tests that prove **both** the allowed
path and the denied direct path.

## Acceptance gate

The release gate is
[`LAB-REVISION-ACCEPTANCE-TESTS.md`](LAB-REVISION-ACCEPTANCE-TESTS.md): shared
production gates, per-lab criteria, the cross-lab regression suite, and the
Definition of Done. A lab is production-ready only when all P0 pass and at least
90% of P1 pass with documented exceptions.

### What is automated today

| Gate area | Status |
|---|---|
| Metadata and schema (COMMON-015 part) | Automated: `validate_lab_metadata.py`, `check-lab-counts.py` |
| Compose safety and the restricted feature set (COMMON-001 part) | Automated: `validate_lab_compose` at spawn and in the tester |
| Flag and credential exposure (COMMON-010) | Automated: `audit_flag_exposure.py` |
| ATT&CK ID validity (CROSS-016 part) | Automated: submission validation against the bundled catalog |
| Declared topology contract (CROSS-005/006 part) | Automated: `check-lab-topology.py`; audit only until conversion |
| Hint answer keys (CROSS-013 part) | Manual review; add a static scan with the harness |
| Build, start, reset, import (COMMON-002/003/006/008) | Harness exists; clean-build and export/import jobs are per-lab work |
| Network allow/deny, path, negative (CROSS-005/006/007/008) | Requires the topology conversion and a denial probe |
| Evidence, findings, timing, accessibility (COMMON-011/013/014, CROSS-009..012) | Platform supports submission; pilot measurement is manual |

The topology conversion is the first harness deliverable because it supplies the
NETWORK, PATH, and NEGATIVE groups that priorities 1-6 depend on.

## Per-lab scope

### 1. Pinecrest Family Practice - Final Exam

Too similar to Atlas (practice final) and Kestrel (mock final): all three assess
SNMP enumeration, SMB credential leakage, restricted-share access, and basic SQL
injection.

Revision scope: **major redesign**.

- Replace at least two of the three repeated components.
- Keep SMB, but require share inventory, permission analysis, and impact
  reporting.
- Replace direct SNMP token extraction with multi-OID infrastructure
  reconstruction.
- Replace `' OR '1'='1` with a different web problem: directory traversal,
  insecure API authorization, exposed configuration, or command injection.
- Add one plausible decoy service.
- Require an evidence index and findings report.
- Use unseen credentials, filenames, account names, and service layouts.
- Prohibit answer-revealing hints during the exam.

Acceptance: no solution step is structurally identical to the practice exam; at
least four competencies; at least one interpretation task; evidence for each
finding; Atlas completers cannot pass by pattern recognition.

### 2. Kestrel Architecture Studio - Mock Final

The Atlas/Pinecrest workflow with reordered tokens; rehearsal, not transfer.

Revision scope: **major redesign**.

- Nmap/NSE configuration assessment.
- Non-standard service discovery.
- Exposed application configuration.
- SSH access.
- Command-history or environment-variable analysis.
- Short risk-prioritisation report.
- Remove: SNMP token -> SMB credential -> restricted share -> basic SQLi.

Acceptance: no direct SNMP token in `sysContact`; no identical public-share to
restricted-share chain; no basic auth-bypass payload; at least one decoy
finding; rank three findings by business impact; no hints, solution available
after submission.

### 3. Apex Meridian Group - Blind Penetration Test

Story says the backend is not externally reachable; topology allows direct
attacker-to-backend SSH. Reuses SUID `find`.

Revision scope: **architecture and assessment**.

- Remove direct attacker access to the backend.
- Force Attacker -> Document Portal -> Backend.
- Add negative tests proving direct access fails.
- Replace SUID `find` with a different family: capabilities, writable systemd
  unit, unsafe cron, broad sudo, writable service script.
- Reduce the final hint to methodology.
- Require documentation of traversal, configuration exposure, credential
  compromise, and backend access.

Acceptance: direct SSH fails; access only via the portal/pivot; escalation not
repeated from a prerequisite; tests prove allowed and denied routes; remediation
for traversal and secret exposure.

### 4. Nexus Dynamics - Full Penetration Test (Midterm)

Direct attacker access to a "core" server; a later hint reveals most of the
solution.

Revision scope: **architecture and exam integrity**.

- Remove direct core access until the perimeter is compromised.
- Replace the repeated SUID `find` escalation.
- Remove full-solution hints from the graded midterm.
- Point deductions for optional methodological hints.
- Add an attack-chain-breaker question: which single remediation interrupts the
  most stages?

Acceptance: core unreachable before perimeter compromise; tests cover injection,
secret discovery, pivoting, escalation, evidence; hints cannot disclose
credentials, paths, or complete commands; at least 30% of the grade from
findings, evidence, and remediation.

### 5. Zenith Global - Capstone CTF

Strong integrative exercise; direct reachability undermines the three-tier
chain; SUID Python is obvious.

Revision scope: **architecture and capstone rigour**.

- Enforce Internet -> Web -> Application -> Database.
- Prevent direct attacker access to application and database.
- Replace SUID Python with a less obvious but curriculum-aligned escalation.
- Require a full finding set.
- Add a detection question per attack phase.
- Provide two valid approaches to one stage.

Acceptance: database and application unreachable from the attacker network; the
chain is enforced; at least four documented findings; evidence says what it
proves and does not prove; scoring covers execution, evidence quality, impact,
and remediation.

### 6. Titan Global Industries - Black Box CTF

Labelled black box, but hosts are directly reachable, one route exists, and late
hints reveal the chain.

Revision scope: **assessment authenticity**.

- Enforce Attacker -> Alpha -> Bravo -> Charlie -> Delta.
- Remove direct access to later systems.
- Add irrelevant ports and a plausible dead end.
- Provide more than one discovery route for a critical credential.
- Replace answer-revealing hints with scope reminders and tool-category hints.
- Require an attack-path diagram and evidence record.

Acceptance: later hosts unreachable until the pivot; at least one irrelevant
service; at least one lead disproven by evidence; learners separate confirmed,
probable, and unsupported conclusions; "black box" only if details are genuinely
undisclosed.

### 7. Blackrock Dynamics - Hash Relay

Title and mapping say relay/AiTM; the lab teaches exposed hashes, cracking,
plaintext credential discovery, and valid-account pivoting.

Revision scope: **conceptual correction**.

- Rename to one of: Credential Exposure Cascade, Credential Pivot Chain,
  Multi-Account Compromise, Credential Discovery and Lateral Movement.
- Correct the mappings: unsecured credentials, credentials in files, password
  stores/hashes, valid accounts, remote services if SSH is central.
- Require the chain: initial account -> exposed backup -> recovered hash ->
  cracked credential -> engineer access -> plaintext secret -> DevOps access.

Acceptance: no relay reference unless relay is implemented; mappings match
observed actions; each root cause identified separately (exposed backup, weak
password, plaintext secret, excessive trust); the report separates discovery
from use.

### 8. Obsidian Analytics - Encrypted Exfiltration

Teaches discovery, Base64, GPG, history, hex; no exfiltration or C2, so the
title and T1041 are misleading.

Revision scope: choose one.

- **Option A (rename):** Protected Export Recovery, Data Concealment Analysis,
  or Encoded and Encrypted Artifact Recovery; map to discovery/deobfuscation.
- **Option B (add real controlled exfiltration):** stage, package, transfer to a
  controlled internal collection endpoint, identify it in logs, propose a
  detection. Stronger for Level 4.

Acceptance: if "exfiltration" remains, a transfer occurs; mapping matches network
behaviour; learners classify Base64/hex as encoding and GPG as encryption; the
final hint does not give every command and passphrase; document the operational
failure that exposed the passphrase.

### 9. Service Interaction

Follows Multi-Service Discovery and regresses to one FTP interaction; the flag
sits in the welcome banner.

Revision scope: **merge or repurpose** as Service Assessment and Trust
Validation:

- FTP, HTTP, SMTP or a custom TCP service.
- Banners that may be inaccurate.
- Authentication-method discovery and anonymous-access testing.
- Evidence-backed service identification.
- Questions: what is running, what is anonymous, which banner claims are
  trustworthy, what to remediate first, what evidence supports each conclusion.

Acceptance: a new competency beyond Multi-Service Discovery; no flag in a
banner; at least one incomplete or misleading banner; an asset/exposure
inventory; anonymous access and protocol risk graded. If not worthwhile, merge
the unique content into Multi-Service Discovery and retire the lab.

### 10. SSH Service Detection

First Linux lab; currently teaches "run command, read flag, submit".

Revision scope: **foundational redesign**. The outcome is an asset record:

| Field | Student records |
|---|---|
| Host | discovered address or hostname |
| Port | 22 |
| Protocol | TCP |
| Service | SSH |
| Product | OpenSSH |
| Version | observed version |
| Evidence | Nmap output |
| Exposure | Remote administration |
| Next step | Configuration assessment |

Add: "What does the scan prove, and what does it not prove?" Expected: an
accessible endpoint responded like SSH; it does not prove credentials, secure
configuration, exploitability, or compromise.

Acceptance: the service record is required, not only a flag; learners explain
port versus service identity; 20-30 minutes for a true beginner; terminology
introduced before use; the next lab builds on the inventory.
