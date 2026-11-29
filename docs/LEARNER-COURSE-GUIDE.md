# OpenCyberRange learner course guide

## Linux security and evidence-based assessment

- **Length:** 12 weeks
- **Commitment:** 4-6 hours per week
- **Delivery:** in person, online, or hybrid
- **Environment:** isolated OpenCyberRange labs
- **Level:** foundational to intermediate
- **Assessment:** practical work, evidence, findings, remediation

## Course description

Develop practical Linux security assessment and investigation skills through
isolated hands-on labs. You will learn to discover systems and services, evaluate
exposed services, investigate authenticated Linux environments, identify
insecure files, credentials, permissions, and administrative practices, analyze
privilege escalation, follow evidence across systems, validate segmentation,
detect selected activity, document findings, and recommend root-cause controls.

The course uses capture-the-flag elements, but finding a flag is not the primary
measure of success. You will explain how you reached a conclusion, provide
evidence, identify limitations, assess impact, and recommend a practical
response. The goal is a repeatable, defensible investigation process.

## Learning outcomes

By the end, you can:

1. Discover hosts and services in an authorized scope.
2. Distinguish an open port from a verified service.
3. Use service-specific tools for configuration information.
4. Build an evidence-supported asset and attack-surface inventory.
5. Identify information disclosure and insecure configuration.
6. Investigate files, environment variables, history, scripts, and processes.
7. Identify common Linux privilege-escalation conditions.
8. Explain how separate weaknesses combine into an attack path.
9. Validate segmentation and trust boundaries.
10. Correlate evidence across services and systems.
11. Distinguish confirmed findings from assumptions.
12. Explain what evidence proves and does not prove.
13. Produce clear, reproducible findings.
14. Rank findings by technical and organizational impact.
15. Recommend controls that address root causes.
16. Identify logs or detections that could reveal the activity.
17. Complete an unfamiliar assessment with limited guidance.

## Who should take it

Cybersecurity, IT, networking, and software-development students; system
administrators; junior analysts; community learners with foundational technical
experience; professionals refreshing practical skills. No prior
penetration-testing experience is needed.

## Prerequisites

Open and use a terminal; navigate directories; list normal and hidden files;
read text files; identify the current user; explain IP addresses and ports;
connect to a supplied SSH host; save command output; distinguish command from
output; understand authorized scope.

A short readiness activity is provided. Additional introductory Linux and
networking resources are available.

## Required technology

Modern browser; reliable connection; OpenCyberRange access; SSH client or the
embedded terminal; a text editor for notes and reports. No specific personal OS
unless the instructor identifies a requirement. All testing occurs in assigned
isolated labs.

## Before your first lab

If you have never used a cyber range, these six answers are the whole
orientation. Nothing here needs to be installed on your own computer.

### Where the terminal is

The lab runs inside a **browser desktop**. Open the exercise workspace and choose
the **Desktop** tab; the terminal is the terminal application in that desktop
(for example, Terminal or xterm). The desktop is the machine you work on.

### Which machine to use

Use the **browser desktop**, not your own laptop. It is already attached to the
lab network, so the lab's hostnames resolve there. Commands typed on your own
computer cannot reach the lab.

### Where commands are entered

Type commands into the terminal **inside the desktop**, or into the target's
shell after you connect to it. The course page, workbook, and notes fields are
for writing and evidence; they are not a shell.

### Where lab hostnames come from

The **Briefing** tab lists the target hostnames for this lab, and the lab notes
repeat the addresses you need. Use those names. They resolve only inside the lab,
so do not invent names or reuse addresses from another exercise.

### What a flag looks like

A flag is a short token in braces, for example `OCR{example_token}`. You will
find it in a file, a command's output, or a service response. Case matters, and
the braces are part of the value. Copy the whole thing.

### Where flag submission happens

Open the **Flag** section of the exercise page (the **Flag** button in the
workspace tabs), paste the complete `OCR{...}` value, and submit. A correct flag
is recorded against your evidence. An incorrect one tells you what was wrong so
you can check your evidence rather than guess again.

## Structure

**Week 1 - Orientation and service evidence.** Launch and reset, scope, identify
the host, reachability, port versus service, asset record, what a scan proves.
Deliverable: service record.

**Week 2 - Network and service discovery.** Multiple services, TCP/UDP
enumeration, non-standard ports, protocol-appropriate tools, attack-surface
inventory, prioritization. Deliverable: inventory.

**Week 3 - Service-specific assessment.** Targeted enumeration, authentication
and configuration, versions, version-specific research, version match versus
exploitability, configuration risk. Tools: Nmap/NSE, SSH, SMB, SNMP, HTTP,
service utilities. Deliverable: configuration/version finding.

**Week 4 - Authenticated investigation.** Authorized credentials, identity and
groups, post-authentication information, login messages, access versus impact.
Deliverable: post-auth record and disclosure finding.

**Week 5 - Files, runtime, history.** Application configuration, hidden files,
environment variables, administrative scripts, shell and application history,
backups, runtime data. Document sensitive findings without reproducing full
secrets. Deliverable: evidence index and prioritized exposures.

**Week 6 - Credentials and secret management.** Exposed hashes, offline
cracking, weak and reused passwords, plaintext secrets, discovery versus use,
insecure backups and secret management. Deliverable: credential-exposure chain
with root causes.

**Week 7 - Privilege escalation.** Sudo, SUID, permissions, privileged scripts
and services, professional research (GTFOBins), impact within scope, least
privilege. Deliverable: finding and remediation validation plan.

**Week 8 - Lateral movement and segmentation.** Next reachable asset, where
credentials work, allowed and forbidden paths, multi-host movement, credentials
versus segmentation, every transition documented. Deliverable: attack-path
diagram.

**Week 9 - Detection.** Observe activity, write or modify a detection, validate,
compare malicious and benign, correlate network/application/authentication
evidence, false positives and limitations. Tools: Suricata, packet capture, web
and auth logs, structured events. Deliverable: rule, validation, incident note.

**Week 10 - Findings and remediation.** Concise findings, root cause versus
symptom, technical and business impact, confidence, limitations, practical
remediation, validation. Deliverable: mini assessment report.

**Week 11 - Mock final.** An unfamiliar scenario without a procedural
walkthrough: discovery, service enumeration, a non-standard service,
configuration or credential exposure, post-authentication evidence, a decoy,
risk ranking, a short report. The solution is released only after submissions
close or instructor approval. Deliverable: evidence package.

**Week 12 - Final and reflection.** Independent evidence-based assessment:
scope, unfamiliar systems, appropriate methods, evidence, validation, impact,
controls, professional communication. The final is not an exact copy of the
practice or mock. Deliverable: final report and evidence package.

## How labs work

Read the scenario and scope; identify the question; launch; verify; gather
evidence; hypothesize and test; follow new leads; record commands, outputs, and
artifacts; complete the objective; explain what happened; state what the
evidence does not establish; recommend an action; submit; reset when instructed.

Some labs are guided; others provide less direction. Later assessments expect
independent tool and method selection.

## Evidence requirements

Minimum record: unique evidence ID; date/time; asset; command or method; result;
interpretation; limitation; related finding.

Acceptable: terminal output, service responses, HTTP request/response, pcap
reference, log entry, query result, file metadata, hash, exported structured
data, alerts, screenshots when text is impractical, instructor-observed
actions. Prefer structured text to screenshots.

## Finding format

Title; affected asset; observation; evidence references; impact; practical
exploitability; severity; confidence (high/medium/low); evidence limitations;
root cause; recommendation; validation.

## Assessment and grading

**Intermediate/advanced:** technical 40%, evidence and reproducibility 20%,
findings and impact 20%, remediation and defensive validation 10%, communication
10%.

**Introductory:** technical 50%, evidence 25%, explanation 15%, next step 10%.

A correct flag does not automatically earn full credit. Demonstrate how the
answer was obtained, the evidence, its meaning, what it does not prove, why it
matters, and what should happen next.

## Finding rubric

Score 0-4 across technical accuracy, evidence, impact, remediation, and
communication. A successful exploit with unsupported or exaggerated conclusions
does not receive full marks.

## Hint policy

- Environment verification: no score effect.
- Refocusing question: about 2% in independent assessments.
- Method suggestion: about 5%.
- Tool-category suggestion: about 10%.
- Worked solution: converts the attempt to practice completion.

Worked solutions are released after submission, expiry, or instructor approval.
Approved accessibility support and confirmed platform failures are not hints.

## Authorized use

**Allowed:** scan assigned hosts; interact with assigned services; use synthetic
credentials from your own instance; analyze assigned evidence; modify your
environment within instructions; use approved tools; report unintended
shortcuts responsibly.

**Not allowed:** scan outside scope; access another learner's environment; test
institutional or public systems; reuse lab credentials outside the lab; attack
the control plane; access admin interfaces without authorization; escape a
container; target external services; publish active solutions; share flags or
credentials during graded work.

If you access something outside the expected scope, stop and notify your
instructor.

## Academic integrity

**Permitted in guided labs unless stated otherwise:** discuss concepts, compare
approaches, locate tool documentation, explain errors, review a report for
clarity. Submitted evidence, interpretation, findings, and report must be your
own.

**Prohibited:** sharing flags, complete commands, or credentials; copying
evidence; using another instance's evidence; accessing another learner's
environment; publishing active solutions; submitting unvalidated AI findings;
inspecting instructor-only files.

## AI tools

Use only as your instructor permits. Permitted typically: explain a command or
error, organize notes, improve clarity, suggest questions, review a draft
recommendation. AI must not replace your investigation. You remain responsible
for verifying commands, confirming claims, collecting evidence, identifying
assumptions, protecting credentials, and disclosing assistance.

Do not submit sensitive institutional or learner information, unpublished flags,
or active assessment details to public AI services.

## Reset policy

A reset restores the lab and may remove files, configuration changes, captures,
rules, sessions, routes, and unsaved evidence. Save evidence first.

Approved when startup failed, a documented defect blocks completion, damage is
beyond the objective, or an approved accommodation requires a clean attempt.

Not normally provided for a false lead, a reversible change, a failed first
command, erasing hint/attempt evidence, or a new attempt after seeing the
solution. Reset requests may be recorded during assessments.

## Technical support

Record the lab and version, instance, host/service, command or method, expected,
actual, output, and whether a reset occurred.

**Hostname does not resolve:** spelling; assigned terminal; startup finished;
exact error.

**Service does not respond:** documented port; scope; startup period; timeout
versus refusal versus name-resolution failure.

**Authentication fails:** username; credential source; spaces/punctuation;
intended system; do not guess outside an objective.

**Output differs:** record the version; preserve output; do not alter evidence;
report.

Platform failures are treated separately from learner performance.

## Accessibility

Text alternatives for audio; keyboard workflows; terminal zoom and high
contrast; downloadable text; alternate evidence formats; approved extra time;
accessible instructions; equivalent methods preserving the competency.
Accessibility support is not a hint. Contact the instructor or accessibility
service early.

## Privacy

The course may record launch/reset events, submission times, submitted evidence,
hint usage, scores, and health information. It should not collect unrelated
personal activity or unnecessary device information. Your instructor explains
what is logged, why, who reviews it, retention, grading effect, and correction.
Grading and support data are not used for research without approvals.

## Professional communication

Be accurate, concise, evidence-based, respectful, clear to a reader who did not
complete the lab, and cautious about unsupported conclusions.

Avoid "completely compromised" unless the evidence supports that scope; "the
version is vulnerable" from a banner alone; "no other risk" for a limited
assessment; "this proves the attacker did it" when the evidence only shows the
action was possible.

Prefer: "The assigned account could read the application configuration, which
contained a synthetic database credential. The credential was validated against
the assigned database service. This supports a high-confidence finding of
insecure secret storage and access expansion within the lab scope."

## Note-taking structure

Scope; questions; observations; commands and methods; evidence; hypotheses;
validation; findings; limitations; recommendations; reflection.

## Submission checklist

- Stayed within scope.
- Completed the technical objective.
- Recorded commands or methods.
- Included supporting evidence from my instance.
- Explained what the evidence proves.
- Explained important limitations.
- Identified the affected asset.
- Assessed practical impact.
- Identified the root cause.
- Recommended a relevant control.
- Explained how remediation could be validated.
- Removed unnecessary full credentials or personal information.
- The submission is understandable to someone who did not complete the lab.
- Disclosed hint use or assistance where required.
- Reviewed the integrity requirements.

## What success looks like

Enter an unfamiliar environment without panic; establish scope before testing;
separate observation from assumption; choose tools from the question; follow
evidence across services and systems; recognize when a finding creates a lead;
validate from more than one source where appropriate; identify the boundaries of
the evidence; explain risk clearly; recommend root-cause controls; preserve a
reproducible record; complete an independent assessment responsibly.

Growth is measured not only by reaching the objective, but by the quality,
independence, and defensibility of your work.
