# Lab revision acceptance tests

Purpose: the minimum conditions each revised lab must satisfy before it is
marked **production-ready**. Applies to the ten labs in
[`CURRICULUM-REVISION-PLAN.md`](CURRICULUM-REVISION-PLAN.md).

A lab passes only when:

1. All required automated tests pass from a clean deployment.
2. The intended learner path works without instructor intervention.
3. Prohibited shortcuts fail.
4. Assessed activities align with the stated learning objectives.
5. The submitted evidence demonstrates understanding, not just flag recovery.
6. A fresh export/import produces the same working lab.
7. No flag, credential, or complete solution is unintentionally exposed through
   container metadata, environment variables, image history, or ordinary file
   inspection.

## Test categories

BUILD, START, NETWORK, CONTENT, PATH, NEGATIVE, ASSESSMENT, RESET,
ACCESSIBILITY, SECURITY.

Severity: **P0** release blocker; **P1** required before production release;
**P2** recommended quality improvement.

## Standard production gates

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| COMMON-001 | P0 | Validate Compose configuration | `docker compose config` exits 0. |
| COMMON-002 | P0 | Build all images without cache | Clean build completes without errors or undeclared dependencies. |
| COMMON-003 | P0 | Start complete environment | All required services start within 120 seconds. |
| COMMON-004 | P0 | Validate service readiness | Every learner-facing service responds on its documented hostname and port. |
| COMMON-005 | P0 | Validate resource controls | Every service has CPU and memory limits. |
| COMMON-006 | P0 | Validate clean import | Exported lab imports into a clean instance. |
| COMMON-007 | P0 | Validate clean learner path | A new learner completes the path without pre-existing state. |
| COMMON-008 | P0 | Validate reset | Reset removes learner changes and restores the environment. |
| COMMON-009 | P0 | Validate isolation | A learner cannot reach another learner's lab network or container. |
| COMMON-010 | P0 | Inspect accidental answer exposure | Flags and solution credentials do not appear in Compose values, labels, image history, process arguments, or unauthenticated banners unless intended. |
| COMMON-011 | P1 | Validate evidence submission | Required evidence submits and binds to the correct learner and attempt. |
| COMMON-012 | P1 | Validate hints | Hints get progressively stronger without revealing the complete solution. |
| COMMON-013 | P1 | Validate estimated time | Median pilot completion within ±25% of the published estimate. |
| COMMON-014 | P1 | Validate accessibility | Essential evidence does not rely solely on colour, audio, or inaccessible terminal formatting. |
| COMMON-015 | P1 | Validate documentation | Titles, slugs, prerequisites, ports, credentials, workbooks, and objectives agree across manifest, lab definition, Compose, and instructions. |

## 1. Pinecrest Family Practice - Final Exam

Redesign so it measures independent transfer, not memorisation of the Atlas or
Kestrel sequence.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| PINE-001 | P0 | Compare with practice and mock | No more than one major mechanism shared with both Atlas and Kestrel. |
| PINE-002 | P0 | Remove repeated basic SQLi | Cannot pass with only `' OR '1'='1` or an equivalent memorised bypass. |
| PINE-003 | P0 | Assess four competencies | Enumeration, evidence interpretation, access-control analysis, and risk assessment. |
| PINE-004 | P0 | Include an unfamiliar task | One task applies a learned principle in a new context. |
| PINE-005 | P0 | Add decision-making | A plausible decoy must be investigated and rejected with evidence. |
| PINE-006 | P0 | Validate independent completion | No graded hint gives an exact command, credential, parameter, path, or answer. |
| PINE-007 | P0 | Require findings | At least three findings with asset, evidence, impact, confidence, remediation. |
| PINE-008 | P0 | Require evidence index | Every finding references output, log, screenshot, artifact, or response body. |
| PINE-009 | P1 | Assess healthcare impact | Distinguish PHI, operational data, credentials, and non-sensitive data. |
| PINE-010 | P1 | Validate negative conclusion | One question asks what the evidence does not prove. |
| PINE-011 | P1 | Score interpretation | At least 30% of score from findings, evidence, impact, and remediation. |
| PINE-012 | P1 | Pilot discrimination | Memorised workflow does not pass without interpreting new evidence. |

Release decision: fails if repeating Atlas/Kestrel with substitutions passes.

## 2. Kestrel Architecture Studio - Mock Final

Broaden the competency mix beyond SNMP, SMB, and basic SQLi.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| KEST-001 | P0 | Replace repeated chain | Not the SNMP-token, public-SMB-credential, restricted-share, basic-SQLi sequence. |
| KEST-002 | P0 | Assess configuration intelligence | NSE or comparable enumeration identifies a meaningful configuration issue. |
| KEST-003 | P0 | Non-standard service discovery | A required service is not identifiable from the port number alone. |
| KEST-004 | P0 | Post-authentication evidence | Analyse history, environment, process state, or an admin script. |
| KEST-005 | P0 | Add a decoy | A plausible finding is irrelevant or lower priority and excluded. |
| KEST-006 | P0 | Require risk ranking | Rank at least three findings with a defensible order. |
| KEST-007 | P0 | No-hint mode | Graded mock final has no solution-revealing hints. |
| KEST-008 | P1 | Post-assessment solution | Worked solution only after submission, release, or expiry. |
| KEST-009 | P1 | Attack-surface inventory | Host, port, protocol, service, version, exposure, evidence. |
| KEST-010 | P1 | False-positive handling | Explain why one artifact is not part of the path. |
| KEST-011 | P1 | Validate timing | 80% of prepared learners finish in the exam window. |
| KEST-012 | P1 | Validate transfer | Solvable without the exact filenames, credentials, or layout. |

Release decision: fails if the primary difference is names and token order.

## 3. Apex Meridian Group - Blind Penetration Test

Make backend access require a pivot; replace SUID find.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| APEX-001 | P0 | Block direct backend SSH | TCP/22 unreachable from the attacker network. |
| APEX-002 | P0 | Allow intended pivot | The permitted pivot host reaches backend SSH. |
| APEX-003 | P0 | Validate route before compromise | No route, proxy, port, or hostname bypasses the portal. |
| APEX-004 | P0 | Validate traversal safely | Only intended synthetic artifacts; no host or platform secrets. |
| APEX-005 | P0 | Require traversal discovery | The credential config is not available through the normal workflow. |
| APEX-006 | P0 | Replace SUID find | Capabilities, cron, writable service script, sudo, or systemd. |
| APEX-007 | P0 | Validate escalation prerequisites | Succeeds only after discovering and interpreting the permission/configuration issue. |
| APEX-008 | P0 | Prevent solution leakage | No hint discloses parameter, path, credential, or command. |
| APEX-009 | P1 | Require findings | Separate findings for traversal, config disclosure, credential exposure, segmentation failure, escalation. |
| APEX-010 | P1 | Require remediation | Canonical path validation, secret rotation, network restriction, escalation fix. |
| APEX-011 | P1 | Verify limited knowledge | Instructions hide hostname, credential location, escalation mechanism. |
| APEX-012 | P1 | Detection evidence | Web, SSH, and privilege activity reconstruct the attack. |

Release decision: any direct attacker-to-backend route is P0.

## 4. Nexus Dynamics - Full Penetration Test (Midterm)

Protect midterm integrity and enforce perimeter-to-core movement.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| NEXUS-001 | P0 | Block direct core access | No direct core management or application service. |
| NEXUS-002 | P0 | Require perimeter compromise | Core reachable only through the perimeter or pivot. |
| NEXUS-003 | P0 | Validate command injection | Discoverable from behaviour; parameter not named in instructions. |
| NEXUS-004 | P0 | Contain injection | No host, control plane, other labs, or internet. |
| NEXUS-005 | P0 | Replace repeated escalation | Not SUID find and not a prerequisite reproduction. |
| NEXUS-006 | P0 | Remove answer-key hints | No username, password, path, exploit string, or command. |
| NEXUS-007 | P0 | Weight professional evidence | At least 30% from findings, evidence, impact, remediation, reproducibility. |
| NEXUS-008 | P0 | Validate all stages | Recon, injection, evidence, credential use, pivot, escalation, objective. |
| NEXUS-009 | P1 | Chain-breaking control | Identify the control that interrupts the largest portion of the chain. |
| NEXUS-010 | P1 | Record hint penalties | Optional hint use is logged and reduces score without blocking. |
| NEXUS-011 | P1 | Assessment fairness | Techniques introduced before; scenario and solution not. |
| NEXUS-012 | P1 | Audit reconstruction | Logs verify the route without relying on the flag. |

Release decision: fails if the final hint is a complete solution.

## 5. Zenith Global - Capstone CTF

Enforce the three tiers and elevate the capstone to a full assessment.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| ZEN-001 | P0 | Enforce tiered network | Only attacker-web-app-database. |
| ZEN-002 | P0 | Block inner tiers | No direct application management or database ports. |
| ZEN-003 | P0 | Validate web entry | Authorization weakness only through the intended web/API workflow. |
| ZEN-004 | P0 | Prevent credential shortcut | Inner credentials unusable from the attacker network. |
| ZEN-005 | P0 | Replace obvious SUID Python | Less obvious, curriculum-aligned misconfiguration. |
| ZEN-006 | P0 | Validate chain | Each stage required before the next. |
| ZEN-007 | P0 | Require full findings | Authorization, credential exposure, escalation, secret management, database compromise. |
| ZEN-008 | P0 | Attack-path narrative | Findings connect into an evidence-supported path. |
| ZEN-009 | P1 | Alternate method | One stage solvable two defensible ways. |
| ZEN-010 | P1 | Detection mapping | A log source or detection opportunity per phase. |
| ZEN-011 | P1 | Business impact | Explain the data or process at risk. |
| ZEN-012 | P1 | Capstone independence | No hint exposes all credentials, locations, commands. |
| ZEN-013 | P1 | Reproducibility | Another analyst can reproduce each finding from the evidence index. |

Release decision: fails if any protected tier is directly reachable.

## 6. Titan Global Industries - Black Box CTF

Genuine progressive reachability and uncertainty.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| TITAN-001 | P0 | Restrict initial scope | Only the approved entry target/range is disclosed. |
| TITAN-002 | P0 | Progressive reachability | Bravo, Charlie, Delta unreachable directly. |
| TITAN-003 | P0 | Require pivot progression | Each later system only from the preceding zone/host. |
| TITAN-004 | P0 | Add irrelevant surface | One reachable service is benign or irrelevant. |
| TITAN-005 | P0 | Add a disproven lead | One plausible artifact rejected with evidence. |
| TITAN-006 | P0 | Remove full-solution hints | No complete chain or exact credentials. |
| TITAN-007 | P0 | Validate black-box terminology | If roles/architecture are disclosed, rename to limited-knowledge or guided. |
| TITAN-008 | P0 | Require confidence levels | Confirmed, probable, unsupported. |
| TITAN-009 | P1 | Attack-path diagram | Hosts, boundaries, credentials, pivots, evidence per transition. |
| TITAN-010 | P1 | Two discovery routes | One critical credential or relationship from two sources. |
| TITAN-011 | P1 | No out-of-order completion | The final host cannot complete before earlier stages. |
| TITAN-012 | P1 | Measure investigation quality | Reward correct rejection and documented reasoning. |

Release decision: "black box" only if information and connectivity are genuinely
restricted.

## 7. Blackrock Dynamics - Credential Exposure Cascade

Correct the name and mappings; make the credential chain explicit.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| BLACK-001 | P0 | Correct the title | No "Hash Relay" unless relay is implemented. |
| BLACK-002 | P0 | Correct ATT&CK mappings | Exposure, credentials in files, cracking, valid accounts, remote services. |
| BLACK-003 | P0 | Remove AitM mapping | T1557 absent unless interception/relay occurs. |
| BLACK-004 | P0 | Validate exposed backup | Discover the improperly protected hash backup. |
| BLACK-005 | P0 | Validate cracking | Crack output or equivalent evidence, not a hinted password. |
| BLACK-006 | P0 | Validate first pivot | The recovered credential reaches the next account/host. |
| BLACK-007 | P0 | Second credential exposure | Plaintext or insecurely stored DevOps credentials after the first pivot. |
| BLACK-008 | P0 | Prevent direct final access | The initial account cannot reach the final objective. |
| BLACK-009 | P1 | Chain documentation | Initial access, backup, hash, cracking, engineer, secret, DevOps. |
| BLACK-010 | P1 | Separate root causes | Backup exposure, weak password, plaintext secret, excessive trust. |
| BLACK-011 | P1 | Remediation | Permissions, password quality, secret storage, rotation, account separation. |
| BLACK-012 | P1 | Terminology | Distinguish cracking, reuse, pivoting, relay. |

Release decision: incorrect naming or mapping is a blocker.

## 8. Obsidian Analytics - Encrypted Exfiltration

Either implement controlled exfiltration or rename.

**Either design**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| OBS-001 | P0 | Classify protections | Base64/hex are encoding; GPG is encryption. |
| OBS-002 | P0 | Separate recovery methods | Each artifact needs the right decode/decrypt. |
| OBS-003 | P0 | Passphrase discovery | Found through evidence, not a hint. |
| OBS-004 | P0 | Prevent answer leakage | No hint gives all commands, paths, secrets. |
| OBS-005 | P1 | Require findings | Exposure, insecure passphrase storage, hidden data, inadequate controls. |
| OBS-006 | P1 | Data handling | Extracted synthetic data stays in the isolated lab. |

**If "Exfiltration" remains**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| OBS-007 | P0 | Controlled transfer | Stage and transfer data to an approved collection endpoint. |
| OBS-008 | P0 | Network evidence | Observable network, proxy, application, or IDS evidence. |
| OBS-009 | P0 | Correct mapping | T1041 only with a real or simulated exfiltration channel. |
| OBS-010 | P0 | Restrict egress | Only the internal collection endpoint; public egress blocked. |
| OBS-011 | P1 | Require detection | A practical way to detect or prevent the transfer. |
| OBS-012 | P1 | Validate objective | Recovery and transfer verification both required. |

**If renamed**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| OBS-013 | P0 | Rename consistently | Manifest, definition, workbook, UI, docs. |
| OBS-014 | P0 | Remove exfiltration mapping | No network-exfiltration claim when none occurs. |
| OBS-015 | P1 | Align outcomes | Discovery, classification, decoding, decryption, secret-management failure. |

Release decision: "Encrypted Exfiltration" fails if no transfer occurs.

## 9. Service Interaction

Create a distinct protocol-assessment competency or merge.

**Standalone redesign**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| SERV-001 | P0 | Unique learning value | At least one competency not measured in Multi-Service Discovery. |
| SERV-002 | P0 | Remove banner flag | No answer in the FTP welcome banner. |
| SERV-003 | P0 | Multiple protocols | At least three services, protocol-appropriate methods. |
| SERV-004 | P0 | Misleading banner | One service not reliably identifiable from the banner. |
| SERV-005 | P0 | Evidence-backed identity | Version detection, protocol response, or service-specific enumeration. |
| SERV-006 | P0 | Assess anonymous access | Determine anonymous/guest access and explain risk. |
| SERV-007 | P0 | Exposure inventory | Service, port, product, auth method, exposed information, risk, evidence. |
| SERV-008 | P1 | Risk prioritisation | First exposure to remediate, justified. |
| SERV-009 | P1 | Banner vs truth | Banners can be hidden, changed, proxied, misleading. |
| SERV-010 | P1 | Defensive recommendations | SFTP, disable anonymous, limit management interfaces. |

**Merge or retirement**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| SERV-011 | P0 | Preserve unique content | Fold into Multi-Service Discovery or a named successor. |
| SERV-012 | P0 | Update prerequisites | No reference to the retired slug. |
| SERV-013 | P0 | Preserve learner records | Completion evidence viewable and mapped to the successor. |
| SERV-014 | P1 | Migration note | Release documentation explains the merge. |

Release decision: fails if it remains a shorter repetition.

## 10. SSH Service Detection

Evidence-first habits at the start of the Linux pathway.

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| SSHDET-001 | P0 | True beginner path | 20-30 minutes with basic terminal familiarity. |
| SSHDET-002 | P0 | Terms before use | Port, protocol, service, banner, version, SSH explained first. |
| SSHDET-003 | P0 | Basic discovery | Correct target and TCP/22 reachable. |
| SSHDET-004 | P0 | Service verification | Confirm SSH behaviour, not port alone. |
| SSHDET-005 | P0 | Replace banner flag | A completed service record, not an `OCR{}` string. |
| SSHDET-006 | P0 | Asset record | Host, port, protocol, service, product, version, evidence, exposure, next step. |
| SSHDET-007 | P0 | Limits of evidence | Open SSH does not prove credentials, configuration, exploitability, compromise. |
| SSHDET-008 | P1 | Command independence | Nmap or an approved equivalent. |
| SSHDET-009 | P1 | Prerequisite evidence | The record is reused by the next lab. |
| SSHDET-010 | P1 | Safe scope | Only the assigned lab target/range. |
| SSHDET-011 | P1 | Error recovery | Resolution errors, timeouts, starting service. |
| SSHDET-012 | P1 | Student explanation | 80% of beginners explain port vs service. |

Release decision: fails if a learner can pass without a service record.

## Cross-lab regression suite

**Assessment diversity**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| CROSS-001 | P0 | Repeated solution patterns | No final/mock/practice share a complete three-stage chain. |
| CROSS-002 | P0 | Repeated escalation | No identical technique without substantially different reasoning. |
| CROSS-003 | P0 | Repeated payloads | Assessment-critical payloads are not identical. |
| CROSS-004 | P1 | Competency coverage | Set covers discovery, service analysis, evidence, access control, secrets, privilege, segmentation, reporting, remediation. |

**Network enforcement**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| CROSS-005 | P0 | Prohibited paths | Every segmented lab proves forbidden connections fail. |
| CROSS-006 | P0 | Intended paths | Required pivots succeed only from the correct host/zone. |
| CROSS-007 | P0 | DNS exposure | Internal names not resolvable from unauthorised networks. |
| CROSS-008 | P0 | Published ports | No internal service accidentally published. |

**Evidence-based assessment**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| CROSS-009 | P0 | Supporting evidence | Intermediate/advanced labs cannot get full credit from a flag. |
| CROSS-010 | P0 | Findings | Every assessment requires at least one structured finding. |
| CROSS-011 | P1 | Uncertainty | "Proves" and "does not prove". |
| CROSS-012 | P1 | Remediation | Technically relevant fix and validation method. |

**Hint quality**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| CROSS-013 | P0 | Direct answers | No flags, plaintext credentials, or complete exploit commands in graded hints. |
| CROSS-014 | P1 | Progressive scaffolding | Concept, then method, then tool category. |
| CROSS-015 | P1 | Separate solutions | Full walkthroughs outside hints, released after completion/approval. |

**Mapping quality**

| ID | Pri | Acceptance test | Pass condition |
|---|---|---|---|
| CROSS-016 | P0 | Validate technique | Mapping matches an observable learner or adversary action. |
| CROSS-017 | P0 | Reject inherited mappings | Generic or inherited mappings with no evidence fail. |
| CROSS-018 | P1 | Record rationale | Short rationale and supporting artifact per mapping. |

## CI execution order

1. Schema and metadata validation
2. Compose configuration validation
3. Static secret and flag exposure
4. Clean image build
5. Startup and health
6. Network allow/deny
7. Intended path
8. Shortcut and bypass
9. Evidence submission
10. Reset and repeatability
11. Export/import
12. Full regression

## Definition of Done

- All P0 pass.
- At least 90% of P1 pass, with documented exceptions.
- No unresolved critical/high containment issue.
- A non-author completes the lab from a clean deployment.
- At least three representative learners complete a pilot.
- Median completion within 25% of the estimate.
- Objectives map directly to graded actions.
- Flag-only completion cannot earn a full score.
- Network and trust boundaries are technically enforced.
- Reset and repeat without manual repair.

A lab that passes technical tests but fails assessment alignment is
**technically operational, educational revision required**, not
production-ready.
