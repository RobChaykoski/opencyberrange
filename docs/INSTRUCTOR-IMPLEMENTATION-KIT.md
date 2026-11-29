# OpenCyberRange instructor implementation kit

## Linux security and evidence-based assessment pathway

- **Status:** instructor draft
- **Pathway length:** 12 weeks (8- and 6-week variants below)
- **Learner effort:** 4-6 hours per week
- **Delivery:** in-person, hybrid, synchronous online, or supervised asynchronous
- **Cohort:** 16-24 recommended; 30 maximum without teaching assistance
- **Platform:** OpenCyberRange
- **Assessment philosophy:** evidence, interpretation, impact, and remediation,
  not flag submission alone

## 1. Purpose

This kit helps an instructor prepare learners, validate the environment, explain
the structure, deliver guided and assessment labs, separate technical completion
from demonstrated competency, grade findings and evidence, support without
disclosing solutions, handle failures and mistakes, support different
backgrounds, maintain integrity, collect only necessary evidence, run the
midterm/mock/final, and contribute defects back to the project.

It is not a substitute for the deployment documentation. It covers delivery,
support, assessment, and operations.

## 2. Intended audience

Post-secondary cybersecurity, IT, networking, and software-development students;
system administrators; junior analysts; community learners with foundational
Linux and networking knowledge; professionals refreshing practical skills.

Not a first introduction to computing. Learners should already understand files
and directories, command-line navigation, IP addresses and ports, basic
client-server communication, users/passwords/permissions, local versus remote
systems, and authorized-testing boundaries. No prior penetration-testing
experience is required.

## 3. Course learning outcomes

By the end, a successful learner can:

1. Discover hosts and exposed services in an authorized scope.
2. Distinguish a port number from a verified service identity.
3. Use service-specific tools for configuration and exposure information.
4. Build an evidence-supported asset and attack-surface inventory.
5. Identify information disclosure, credential exposure, and insecure service
   configuration.
6. Assess files, history, environment variables, and scripts after authorized
   access.
7. Identify common Linux privilege-escalation conditions.
8. Explain how separate weaknesses combine into an attack path.
9. Validate segmentation and trust-boundary failures.
10. Correlate evidence across hosts and services.
11. Distinguish confirmed findings from assumptions.
12. Explain what evidence proves and does not prove.
13. Produce reproducible findings.
14. Prioritize by technical and organizational impact.
15. Recommend controls that address root causes.
16. Identify detection opportunities for major attack stages.
17. Complete an unfamiliar assessment without a procedural walkthrough.

## 4. Instructional philosophy

### 4.1 Evidence before conclusions

A complete submission normally includes the technical result, supporting
evidence, interpretation, impact, confidence, limitations, remediation, and a
validation method. A flag without evidence does not earn full credit.

### 4.2 Process before tool memorization

Scope, observe, hypothesize, select a method, collect evidence, validate,
consider alternatives, assess impact, recommend a control, document.

### 4.3 Support without solution disclosure

Help the learner identify the next reasoning step, not the next command.
Preferred: "What evidence do you currently have about the service?" Avoid:
"Run `nmap -sV -p 22 target`."

### 4.4 Safe failure

Learners may choose an unhelpful tool, follow a false lead, misread a banner,
use a wrong filter, damage the lab and reset, or revise a finding. Separate
productive failure from environment failure.

### 4.5 Assessment measures transfer

Practice may scaffold. Assessments apply the same principles in an unfamiliar
context. The mock and final must not reproduce the same hosts, credentials,
paths, payloads, or sequence.

## 5. Delivery models

### 12-week model

| Week | Theme | Representative activity | Primary evidence |
|---:|---|---|---|
| 1 | Orientation and evidence | Scope, platform, SSH service detection | Asset record |
| 2 | Discovery | Multi-service and non-standard ports | Attack-surface inventory |
| 3 | Service enumeration | NSE, FTP, SMB, SNMP | Configuration finding |
| 4 | Authenticated investigation | SSH access and orientation | Information-disclosure finding |
| 5 | Files and runtime | Files, environment, scripts, history | Evidence index |
| 6 | Credential exposure | Hashes, plaintext, reuse | Credential-exposure chain |
| 7 | Privilege escalation | sudo, SUID, permissions, system config | Privilege finding |
| 8 | Lateral movement | Credential pivoting, multi-host | Attack-path diagram |
| 9 | Detection | Suricata, logs, network evidence | Detection and incident note |
| 10 | Reporting | Finding quality, impact, confidence, controls | Mini report |
| 11 | Mock final | Independent unfamiliar scenario | Assessment package |
| 12 | Final and reflection | Independent final and debrief | Final report |

### 8-week accelerated

Orientation and discovery; enumeration and inventory; authenticated
investigation; history/runtime/credentials; privilege escalation; lateral
movement and segmentation; detection/reporting/mock; final. 7-9 hours per week.

### 6-week intensive

Only for learners with Linux CLI proficiency, basic Nmap, introductory web
security, and prior SSH/SMB/database exposure. 10-12 hours per week.

### Modular workshops

Reconnaissance fundamentals; credential exposure and secrets; privilege
escalation; lateral movement and segmentation; evidence-based reporting; live
detection. Workshop completion is not full pathway completion.

## 6. Environment

**Instructor workstation:** four-core, 16 GB RAM, 40 GB free, current browser
and SSH client, reliable connection, instructor dashboard.

**Host sizing (planning estimate, load-test before delivery):**

| Concurrent | CPU | RAM | Storage |
|---:|---:|---:|---:|
| 8 | 8 vCPU | 32 GB | 150 GB |
| 16 | 16 vCPU | 64 GB | 300 GB |
| 24 | 24 vCPU | 96 GB | 450 GB |
| 32 | 32 vCPU | 128 GB | 600 GB |

**Network:** learners reach only assigned services; instances cannot route to
each other; no public egress unless approved; instructor/admin separate from
learner networks; internal tiers not published; pivoting labs need automated
allow/deny tests; DNS reflects the scenario; reset removes temporary routes and
rules.

**Browser/terminal:** web interface, embedded or approved terminal, downloadable
evidence, accessible text alternatives. Do not require a specific OS unless
unavoidable.

## 7. Pre-course checklist (at least seven days before)

**Platform:** version documented; labs marked production-ready or pilot-ready;
CI available; clean deployment; export/import tested; reset tested per lab;
intended paths pass; prohibited connectivity passes; student packages free of
solutions; instructor guides restricted; submission fields configured; rubrics
configured; time limits configured.

**Instructor:** completed every assigned lab; completed after a clean reset;
reviewed shortcuts and prohibited paths; can separate environment failure from
learner error; reviewed the rubric, accessibility, hint policy, reset policy,
defect process; has the emergency lab-disable control.

**Learners:** roster imported; accounts active; sections/groups configured;
consent and privacy notices; authorized-use restrictions; prerequisite checks;
browser and terminal tested; accommodations addressed; support channel
available.

## 8. Learner prerequisite check

Ungraded readiness: open a terminal; identify the current directory; list
including hidden; move between directories; read a file; identify the current
user; explain IP and port; connect to a supplied SSH host; copy/paste; save
output; distinguish command from output; explain authorized scope.

Learners who cannot complete it receive a short Linux and networking primer, not
exclusion.

## 9. Orientation (60-75 minutes)

Purpose and outcomes; authorized use; platform navigation; launch and reset;
terminal; evidence capture; findings and confidence; hint policy; assessment
rules; support and accessibility.

Demonstrate a safe non-assessed example: launch, verify the target, run a
harmless check, save output, create an evidence record, explain what it proves
and does not prove, reset. Do not demonstrate a graded solution.

## 10. Standard lab delivery

**Before (10-15 min):** scenario, authorization, objective, required evidence,
deliverables, safety, reset policy, hints. Do not explain the full path.

**Active (45-120 min):** monitor health, handle environment failures, ask for
evidence, encourage notes, record confusion, avoid exact credentials/paths/
payloads/commands, distinguish conceptual support from disclosure.

**Debrief (15-25 min):** intended method, alternatives, misleading evidence,
what it proves and does not, root cause, impact, remediation, detection. Release
the walkthrough only after submissions close or approval.

## 11. Support ladder

- **Level 0 - environment verification:** does not count as a hint.
- **Level 1 - refocusing question:** may count in graded work.
- **Level 2 - method suggestion.**
- **Level 3 - tool-category suggestion.**
- **Level 4 - worked recovery:** post-assessment only, after submission,
  expiration, approval, or documented accessibility need with integrity
  preserved.

## 12. Evidence capture standard

Minimum record: unique ID, date/time, asset, command or method, result,
interpretation, limitation, related finding.

Acceptable: terminal output, service response, HTTP request/response, pcap
reference, log entry, query result, file metadata, hash, screenshot when text
is impractical, exported structured artifact, alert, instructor-observed
action.

Evidence should be relevant, legible, attributable, timestamped where practical,
minimal, free of unrelated personal information, reproducible. Do not require
screenshots when structured text is better.

## 13. Finding template

Title; affected asset; observation; evidence references; impact; likelihood or
practical exploitability; severity per rubric; confidence (high/medium/low);
evidence limitations; root cause; recommendation; validation.

## 14. Finding rubric (0-4 each, 20 maximum)

| Dimension | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Technical accuracy | Incorrect | Major errors | Partially correct | Correct | Precise boundaries |
| Evidence | None | Weak/unrelated | Partially supportive | Reproducible | Corroborated with limits |
| Impact | None | Generic | Plausible | Asset-specific | Business-relevant |
| Remediation | None | Generic | Relevant | Root-cause aligned | Validation and residual risk |
| Communication | Unusable | Unclear | Understandable | Professional | Decision-ready |

A successful exploit with unsupported or exaggerated conclusions does not earn
full marks.

## 15. Lab scoring

**Intermediate/advanced:** technical 40%, evidence and reproducibility 20%,
findings and impact 20%, remediation and defensive validation 10%, communication
10%.

**Introductory:** technical 50%, evidence 25%, explanation 15%, next step 10%.

Flag-only completion must not earn full credit.

## 16. Hint scoring

Guided labs need not deduct unless independence is an objective. Assessments:
environment 0%, refocus 2%, method 5%, tool category 10%, worked solution
converts to practice completion. Do not penalize approved accessibility,
confirmed environment failures, documentation corrections, outages, or
infrastructure-caused resets.

## 17. Lab progression

**Foundation:** SSH Service Detection, Multi-Service Discovery, Non-Standard
Port Discovery, NSE Script Enumeration, Version-Specific Vulnerability
Identification.

**Authenticated:** SSH Basic Login, SSH File Discovery, SSH Command Execution,
SSH History Analysis.

**Service and credential exposure:** SMB Share Enumeration, SNMP Community
Strings, SNMP Breadcrumb Trail, Password Hash Cracking, Credential Exposure
Cascade.

**Privilege and movement:** SSH Privilege Escalation, SUID Maze, Credential
Pivot Attack, Three-Hop Pivot.

**Defensive:** Live IDS Detection, Brute Force Detection.

**Independent assessment:** Full Penetration Test Midterm, Recovery Operation,
Blind Penetration Test, Mock Final, Final Exam, Capstone CTF.

Preserve prerequisites when shortening.

## 18. Weekly instructor guide

**Week 1 - orientation and service evidence.** Outcomes: launch/reset, scope,
identify host, verify SSH, asset record, what a scan proves. Emphasis: port 22
is not confirmed SSH. Common errors: wrong host, timeout as closed, port as
service, flag without evidence, product versus protocol. Deliverable: service
record.

**Week 2 - attack surface.** Outcomes: multiple services, non-standard ports,
protocol-appropriate tools, inventory. Emphasis: a service is a lead, not a
vulnerability. Errors: default ports only, banners only, missing UDP, equal risk.
Deliverable: inventory with prioritization.

**Week 3 - service assessment.** Outcomes: NSE, authentication/configuration,
version research, exposure versus exploitability. Emphasis: a version match is
not proof. Deliverable: configuration and version records.

**Week 4 - authenticated investigation.** Outcomes: authenticate, record,
identify disclosure, access versus impact. Emphasis: login is not the objective.
Deliverable: post-auth record and disclosure finding.

**Week 5 - files, runtime, history.** Outcomes: config, environment, scripts,
history, sensitive documentation without over-collecting. Emphasis: redact where
full secrets are unnecessary. Deliverable: evidence index and prioritized
exposures.

**Week 6 - credentials and secrets.** Outcomes: hashes, offline cracking, weak
and reused passwords, discovery versus use, compounding secret failures.
Emphasis: root causes include backups, plaintext, privilege, reuse. Deliverable:
chain with separate root causes.

**Week 7 - privilege escalation.** Outcomes: sudo, SUID, permissions, privileged
scripts, GTFOBins, impact, least privilege. Emphasis: explain why it is
dangerous when privileged. Deliverable: finding and mitigation test.

**Week 8 - lateral movement and segmentation.** Outcomes: next asset, authorized
route, allowed/forbidden paths, chain, credentials versus segmentation.
Emphasis: the topology must enforce the narrative. Deliverable: attack-path
diagram with evidence per transition.

**Week 9 - detection.** Outcomes: observe, write/modify a detection, validate,
correlate, false positives. Emphasis: test against malicious and benign.
Deliverable: rule, validation, incident note.

**Week 10 - reporting.** Outcomes: concise findings, root cause, prioritization,
controls, validation. Emphasis: no generic recommendations. Deliverable: mini
report.

**Week 11 - mock final.** No walkthrough; environment help allowed; conceptual
hints recorded; no exact credentials/paths/commands; evidence package; solution
after submission. Deliverable: independent report.

**Week 12 - final.** Verify health; preserve scope; only documented
accommodations; record platform failures separately; no solution-level help;
collect technical results and evidence; require findings and remediation.
Deliverable: final package and report.

## 19. Midterm blueprint

Purpose: independent combination of enumeration, application analysis,
disclosure, credentials, pivoting, escalation, reporting. 120-150 minutes.

Scoring: recon 15%, initial access 15%, credential/evidence 15%, pivot 15%,
escalation 15%, findings/impact 15%, remediation/communication 10%. Pass 65%.
Flag retrieval alone does not pass without explaining the path and evidence.

## 20. Mock final blueprint

Purpose: transfer to an unfamiliar scenario. 150-180 minutes. Required: no
repeated full chain; at least one non-standard service; one decoy; one
post-authentication source; one risk ranking; no procedural hints; solution
after submission.

Feedback on method, evidence quality, unsupported assumptions, prioritization,
remediation, time management. Not only a score.

## 21. Final exam blueprint

Purpose: independent unfamiliar evidence-based assessment. 180 minutes.

Assess at least four: discovery, service enumeration, web/API access control,
file/config disclosure, SMB/SNMP exposure, credentials, post-auth investigation,
escalation, segmentation, evidence correlation, findings, remediation.

Rules: no full-solution hints; approved reference sheet for syntax categories,
not scenario solutions; environment failures pause the learner's time; resets
logged; scope enforced; technical and reporting both graded; practice and final
structurally different.

Scoring: scope/discovery 10%, technical 30%, evidence 20%, findings/impact 20%,
remediation 10%, communication 10%.

## 22. Academic integrity

**Permitted in guided labs:** concepts, general approaches, tool documentation,
error explanations, peer review of clarity. Submitted evidence, interpretation,
findings, remediation, and report must be the learner's own.

**Prohibited:** sharing flags, solution commands, or discovered credentials;
copying evidence; using another instance's evidence; accessing another learner's
environment; publishing active solutions; bypassing the platform to inspect
instructor files; testing outside scope.

**Controls:** randomize credentials/identifiers/flags where practical; bind
evidence to learner and attempt; compare timestamps and instance IDs; different
practice/assessment structures; do not grade only static flags; review
suspiciously identical findings. Controls support fairness, not surveillance.

## 23. Accessibility and inclusion

Text alternatives for audio; no colour-only meaning; terminal zoom and
high-contrast; screen-reader-compatible instructions where practical;
downloadable text output; approved extra time; accessibility support is not a
graded hint; descriptive link/button text; keyboard alternatives; alternate
evidence formats preserving the objective.

Support beginners from software/IT backgrounds with a command glossary, sample
evidence records, a notes template, expected-versus-suspicious output, reset
instructions, an environment diagram, and explicit prerequisites. Reduce
incidental barriers, not the analytical task.

## 24. Privacy and learner data

Collect only what is needed to operate labs, associate submissions, support
instruction, assess learning, improve curriculum, and maintain security.

Avoid unnecessary command-level surveillance, unrelated browsing, unnecessary
device information, keystroke telemetry, and unrelated personal data.

Tell learners what is logged, why, who reviews it, retention, grading effect,
and correction/deletion. Separate grading and research data; obtain ethics review
before research collection.

## 25. Troubleshooting decision tree

**Cannot launch:** account/enrolment; assignment; capacity; image; logs; retry;
clean instance; record as environment issue.

**Hostname does not resolve:** exact name; assigned terminal/network; lab DNS;
container health; test from an authorized container; reset only for DNS/startup.

**Service unreachable:** health; documented port; init time; authorized source;
unauthorized source to preserve segmentation; firewall/network policy; never
publish an internal port as a workaround.

**Learner damaged the environment:** is recovery part of the objective? preserve
evidence; record reset; reset; confirm health; resume from a checkpoint.

**Solution mismatch:** compare version and instructions; verify from a clean
instance; check stale images/cache; confirm flag/validator; pause grading if
reproducible; record and communicate.

## 26. Common learner errors

| Error | Likely cause | Response |
|---|---|---|
| Wrong host | Scope not recorded | Restate scope |
| Common ports only | Default assumptions | Ask what supports completeness |
| Port as service | Concept confusion | Ask how to verify |
| Clicking hints | Low confidence | Record current evidence first |
| Credential without source | Weak evidence habits | Ask for the artifact |
| Version = compromise | Overinterpretation | What does the scan prove? |
| Missing hidden files | Linux basics | Review listing options |
| Credentials used externally | Segmentation misunderstanding | Where should it be valid? |
| Encoding as encryption | Terminology | Compare reversibility and keys |
| Generic remediation | Root cause not identified | Which control prevents it? |
| Decoy as confirmed | Insufficient corroboration | Ask for a second source |
| Flag only | Completion mindset | Return for evidence |

## 27. Debrief template

Scenario recap; objective; evidence chain; key finding; impact; limitations;
defensive controls; detection opportunities; alternate methods; transfer
question.

## 28. Instructor solution guide requirements

Tested version; summary; objectives; starting information; intended path;
alternate paths; expected evidence; required findings; prohibited shortcuts;
known decoys; network allow/deny matrices; reset procedure; expected time;
common errors; marking exemplar; complete solution; troubleshooting; limitations;
version history. Never include guides in student exports.

## 29. Course evaluation

**Operational:** launch success, startup time, reset success, failure rate,
undocumented prerequisites, support requests, hint usage, completion time.

**Learning:** independence, evidence quality, reasoning, root cause, impact,
remediation, transfer.

**Survey (1-5):** objective clarity; knowing what evidence was needed;
environment consistency; hints support without revealing; explaining what
evidence proved; what it did not; applying the lesson elsewhere; level
appropriateness; realism; assessment clarity. Open questions: confusion,
assumed knowledge, hardest evidence, helpful without solution, new explanation.

## 30. Pilot success criteria

| Measure | Target |
|---|---:|
| Successful launch | >=95% |
| Successful reset | 100% |
| Undocumented prerequisite rate | <5% |
| Accessibility-blocking issues | 0 |
| Guided completion without instructor | >=80% |
| Independent assessment completion | 65-80% |
| Correct primary finding explanation | >=80% |
| Full credit without understanding | <10% |
| Median time | within 25% of estimate |
| Instructor delivery without author support | successful |

## 31. Quality-issue report

Lab (title, slug, version, track); category (technical, network, content,
assessment, accessibility, security, reset, export/import, mapping,
performance); severity (critical containment, high invalid assessment, medium
friction, low wording); reproduction; expected; actual; evidence; workaround;
proposed acceptance test.

## 32. Completion checklist

**Before first delivery:** labs completed; rubrics; authorized use; privacy;
platform access; reset; submission; support ladder; accessibility; incident
escalation.

**Before each session:** health; version; instructions; evidence fields; solution
secured; known defects; support channel; reset capacity.

**After each session:** incidents; common errors; confusing instructions; hint
usage; time estimates; accessibility; sample findings; defects; reset/retain per
policy.

## 33. Instructor package contents

This guide; syllabus template; 6/8/12-week schedules; prerequisite check;
orientation deck; learner evidence template; finding template; rubrics; midterm,
mock, and final blueprints; integrity policy; accessibility guidance; privacy
notice template; troubleshooting; health checklist; instructor-only solutions;
marking exemplars; pilot survey; defect template; version log; emergency
lab-disable procedure.

## 34. Definition of successful implementation

Learners launch and complete reliably; instructors deliver without the author;
technical boundaries match the scenarios; assessments measure different
competencies; conclusions have reproducible evidence; flags alone cannot produce
full credit; hints support without answer keys; resets are reliable; marking is
consistent; data collection is purpose-limited; feedback produces revisions; the
final measures transfer rather than memorized commands.

## 35. Quick reference

**Stuck learner:** scope; what is known; what evidence; what is unknown; what
method reduces uncertainty; what result confirms or rejects the hypothesis.

**Reviewing a finding:** accurate; asset clear; evidence supports; impact
realistic; limitations acknowledged; recommendation addresses root cause;
validation possible.

**Reset when:** initialization failed; corruption beyond the objective; a
documented defect blocks completion; approved accommodation requires a clean
attempt. Do not reset for a false lead, a reversible change, debugging an
authorized action, or erasing hint/attempt evidence.

**Unintended shortcut:** preserve evidence; verify from clean; do not penalize
responsible disclosure; record; assess validity; disable/revise if required; add
a regression test.
