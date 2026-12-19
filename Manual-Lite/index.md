# SWOCTS Cyber Range User Manual

SWOCTS Cyber Range is powered by OpenCyberRange.

SWOCTS Cyber Range is a self-hosted platform for hands-on cybersecurity training. It
serves browser-based lab exercises with a browser-delivered **RangeBox** desktop
as the default way to reach lab targets. Direct per-user WireGuard VPN access is
optional for advanced, explicitly authorized learners. The platform organizes
exercises into tracks and instructor courses and gives operators a full
administrative console for users, sessions, and infrastructure.

The manual covers the whole platform from a student's first login through course
instruction and server administration. Read it top to bottom the first time, or
jump to the section that matches your role.

!!! note "Build provenance"
    This manual describes an updated build maintained by Robert Chaykoski, based
    on the original OpenCyberRange/OCR-Lite build by Lewis Heuermann. The updated
    build was created with AI assistance and reviewed by a human maintainer. See
    `BUILD_NOTICE.md` in the repository root for attribution, the AI-assistance
    disclosure, and the list of changes. The original copyright and PolyForm
    Noncommercial licence remain in force. Curriculum ownership, review status,
    framework references, and synthetic-content rules are recorded in
    [Educational material provenance](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/EDUCATIONAL-PROVENANCE.md).

## How the platform fits together

A browser talks to an nginx frontend that serves the single-page application and
proxies the API. A FastAPI backend handles authentication, lab orchestration, and
course logic against a PostgreSQL database, and it drives Docker to start and stop
the lab containers each student works in. Students reach those lab containers
from the browser-delivered RangeBox desktop by default; direct WireGuard VPN
access is optional for advanced, explicitly authorized learners.

```mermaid
flowchart LR
  U[Student browser] --> FE[Frontend nginx]
  FE -->|/api| BE[Backend FastAPI]
  BE --> DB[(PostgreSQL)]
  BE -->|start and stop| L[Lab containers]
  U -. RangeBox (default) .-> L
  U -. Optional advanced VPN .-> L
```

## Manual editions

This is the shared core manual for platform **Release 5** plus the
**Advanced DNA Insights** feature. Community / Academic, Professional, and
Enterprise are cumulative edition profiles on that release. Edition-specific
pages live in the [Professional supplement](09_Professional/index.md) and the
[Enterprise supplement](10_Enterprise/index.md). See
[Manual editions](VERSIONS.md) for the feature matrix.

## What's new in Release 5.63

- **223 lab definitions, 211 with workbooks.** Of those, 176 are in the public
  catalogue and 47 are scoped to an assigned course. The current edition and the
  content enabled on your server decide what you see.
- **Stuck? Ask for help.** Every running exercise now carries a help control that
  opens a support ticket for a person without stopping the lab. See
  [Getting Help When You Are Stuck](02_Student_Guide/34_Getting_Help_When_Stuck.md).
- **Learner support queue.** Administrators work those tickets in
  **Admin → Platform settings → Support**: claim, resolve, and keep a resolution
  note. See [Learner Support Queue](04_Admin_Guide/31_Learner_Support_Queue.md).
- **Tool requirements on each lab.** A lab row names up to three tools the
  exercise expects, so you can pick an exercise that matches the tools you have
  before you launch it.
- **Shuffled answer options.** Knowledge checks and level quizzes present answer
  options in a different order each attempt. Answer by content, not position;
  scoring still uses the authored answer.
- **Safer flags.** Per-session flag rotation is verified end to end, and every lab
  submission path has a regression test. A correct flag is never refused because
  of rotation.
- **Workbook fixes.** The workbook renders styled inside the workspace, and a
  pasted command reaches the terminal without the unsafe-paste dialog.

Earlier releases added the evidence ledger, instructor evidence review, analyst
answers, multi-path career affinity, Authentik SSO, and forced row-level tenant
isolation.

See the
[release tags](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/RELEASES.md)
for the signed release history and the
[production deployment statement](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/PRODUCTION-DEPLOYMENT-STATEMENT.md)
for the deployment record.

## Where to start

- New here? Begin with [Getting Started](01_Getting_Started/01_Platform_Overview.md).
- Working through exercises? See the [Student Guide](02_Student_Guide/01_Student_Dashboard.md)
  and [Working Inside a Lab](02_Student_Guide/06_Working_Inside_a_Lab.md).
  RangeBox is the default access path; direct VPN access is optional for advanced,
  explicitly authorized learners — see the [VPN Setup Guide](05_VPN_Setup_Guide/01_VPN_Overview.md)
  only if your instructor approves it.
- Tracking completion, certificates, and your PDF transcript? See
  [Viewing Your Profile](02_Student_Guide/16_Viewing_Your_Profile.md).
- Writing an analyst answer for an exercise? See
  [Analyst Answers](02_Student_Guide/24_Workbook_Answers.md).
- Checking your evidence or appealing a rejected record? See
  [Evidence portfolio](02_Student_Guide/26_My_Evidence.md).
- Not sure which direction to take? See
  [Journey & mission](02_Student_Guide/27_Your_Journey.md) and
  [The Traditions](02_Student_Guide/30_Traditions.md).
- Want to record what you built, protected, taught, or served? See
  [Impact & recognition](02_Student_Guide/28_Your_Impact.md).
- Wondering what the hidden achievements are? See
  [Recognition](02_Student_Guide/29_Recognition.md).
- Preparing for a certification? See
  [Practice Exams](02_Student_Guide/31_Practice_Exams.md).
- Reviewing learner evidence? See
  [Evidence Review](03_Instructor_Guide/17_Evidence_Review.md).
- Want the full guide to the six Cyber DNA branches, decay and repair, the
  40-hour continuing-education target, and the trend arrows? See
  [Navigating your Cyber DNA](02_Student_Guide/22_Navigating_Your_Cyber_DNA.md).
- Looking for local cybersecurity meetups and community workshops? See
  [Community Events](02_Student_Guide/23_Community_Events.md).
- Exploring where your practice is gaining, what to try next, and how that maps
  to career families and salary context? See
  [Career Atlas and Momentum](02_Student_Guide/21_Career_Atlas_And_Momentum.md)
  (development preview).
- Integrating with the platform API? See the
  [API Reference](11_API_Reference/index.md).
- Need the exact rules for flags, scoring, and lab timing? See the
  [Lab Workflow Reference](06_Lab_Workflow_Reference/01_Lab_Lifecycle_Overview.md).
- Looking for a term or the MISP-aligned definition? See the
  [Glossary](08_Glossary/01_Glossary.md).
- Want to understand how the platform relates to NICE, CS2023, CAE-CD, and
  SFIA 9? See [External Skills Frameworks](02_Student_Guide/25_External_Skills_Frameworks.md).
- Stuck partway through an exercise? See
  [Getting Help When You Are Stuck](02_Student_Guide/34_Getting_Help_When_Stuck.md).
- Something not working? See [Troubleshooting](07_Troubleshooting/01_Login_Issues.md).
- Teaching a course? See the [Instructor Guide](03_Instructor_Guide/01_Instructor_Dashboard.md).
- Running the server? See [Server Deployment](00_Server_Deployment/01_Prerequisites.md)
  and the [Admin Guide](04_Admin_Guide/01_Admin_Panel_Overview.md).
- Prefer direct Docker Compose? See the
  [Docker Compose Deployment Manual](00_Server_Deployment/08_Docker_Deploy_Manual.md).
