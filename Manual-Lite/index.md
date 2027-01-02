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

## What's new in Release 5.65.106

- **Reliable multi-worker startup.** Startup database steps now run one worker at a time under a PostgreSQL advisory lock, avoiding a transient restart when several workers apply schema, ledger, and RLS updates together.
- **Cleaner workbook wiki build.** The BunkerWeb edge-WAF chapter links to the published runbook on GitHub instead of a path outside the wiki tree, and the documentation link checker now catches links that escape a site's docs folder.

## What's new in Release 5.65.105

- **Better on a phone.** The platform shell, navigation, sign-in pages, RangeBox workspace, Workbook, and Manual-Lite now have touch-friendly controls, compact layouts, contained tables and code blocks, and an "Open phone workspace" path instead of desktop-only warnings.
- **New optional WAF and Active Directory labs.** Added three BunkerWeb edge-WAF labs (`web-13-1` to `web-13-3`), two Active Directory labs (`windows-11-11` and `windows-11-12`), and the GoPhish phishing-simulation and vishing-awareness Beginning Cybersecurity labs, with workbook pages, quizzes, and deterministic simulator fixtures.
- **Clearer optional edge and external guidance.** Added the optional BunkerWeb edge-WAF deployment guide, AWS security tooling and OWASP ASVS 4.0 lab maps, Active Directory companion guidance, and the 2027 external-resource evaluation.

## What's new in Release 5.65.104

- **Sign-in stays reachable.** Opening the sign-in page or following a workbook redirect now returns the login screen instead of a directory error, including after a frontend rebuild.

## What's new in Release 5.65.103

- **A clearer start.** The sign-in, registration, and password-recovery pages now share one branded layout with real product screenshots, shorter mobile previews, and lighter brand assets.

## What's new in Release 5.65.102

- **Labs open in the right desktop.** Malware labs now open REMnux, OT and Metasploit labs open Kali, and every Launch opens a desktop matching the panel label. The lab harness also mirrors the platform's KVM accelerator handoff, so VM-backed labs and live-memory exercises run under hardware acceleration in testing.

## What's new in Release 5.65.101

- **RangeBox build fix.** The RangeBox image now installs the `python-snap7` S7comm client from PyPI because the Kali rolling repository no longer ships the `python3-snap7` apt package. This lets the default range desktop image build cleanly again.

## What's new in Release 5.65.100

- **Ready-lab simulator starts fixed.** All 82 newly integrated simulator exercises (plus two older labs with relative bind mounts) now mount their fixtures from the host labs path, so Docker no longer creates stray directories and the simulator containers start reliably.
- **Stricter compose mount validation.** The compose guard rejects relative bind sources and only permits host bind paths through `${LABS_HOST_PATH}/...`, preventing accidental host-path injection. The detection and platform simulator labs passed an end-to-end browser walkthrough on development.

## What's new in Release 5.65.99

- **Hardened markdown rendering.** Lab and workbook prose sanitisation now uses an explicit HTML-only DOMPurify profile and drops form controls, style blocks, inline style attributes, SVG, and MathML.
- **More precise security audits.** The lab isolation audit checks declared target fields instead of narrative text, so synthetic training markers are not misreported as real targets.

## What's new in Release 5.65.98

- **Watchdog recovery fix.** The platform watchdog now holds its single-run lock in the current shell and distinguishes lock contention from a lock error, so scheduled health recovery actually runs.
- **Data-integrity review accuracy.** An administrator review now covers only the writes recorded up to that review. New unattributed writes after it appear as new and require a fresh review, so the health warning reflects current evidence.
- **Role-check hardening.** Unknown role names no longer match a default role level.

## What's new in Release 5.65.97

- **Cryptography and software bills of materials.** The About page now serves a CycloneDX 1.6 Cryptography Bill of Materials (CBOM) beside the backend, frontend, topology-node, and ready-labs simulator SBOMs. The CBOM lists algorithms, protocols, key material, cryptographic libraries, and post-quantum posture, with a readable summary in `docs/CBOM.md`.
- **Third-party licence inventory.** The notices and licence copies cover the ready-labs simulator and tooling (curl, jq, Python 3, BIND/dig, and base images), and the signing-key section now names the active release key.
- **Targeted session extension.** **Extend session** now sends the active lab session ID, so a learner with more than one running lab extends the intended one.
- **Recovery-code-used notices.** Consuming a single-use MFA recovery code sends a best-effort security email with the remaining code count and a prompt to generate a new set.
- **Ready-lab pack.** The catalogue includes 312 lab definitions across 20 tracks, with 301 workbook-mapped labs (264 public, 47 course-scoped, and 1 draft).

## What's new in Release 5.65.87

- **Manual screenshots and consistency.** The two Career GPS figures and the Edit Exercise, Compose, Create Exercise, and Disk Management dialogs were recaptured from the development host. Admin instructions now use the current **Exercise library**, **Platform settings**, and **System health** labels and routes, and Platform settings category and save-button wording matches the UI.

## What's new in Release 5.65.86

- **Admin modal fix.** Create/Edit Track and Level, Disk Management, Create/Edit Exercise, and Launch As dialogs stay open and close normally again: their modal directive bindings now pass close-handler references instead of inline state assignments that reset the dialog during render.
- **Refreshed Career GPS figures.** The two Career GPS manual screenshots were recaptured from the consenting synthetic demo account, and the screenshot script now supports targeted Career GPS and admin-modal refreshes.

## What's new in Release 5.65.85

- **Native confirmation and prompt dialogs.** Destructive actions and data-entry prompts now use the platform dialog instead of blocking browser prompts. The object is named, destructive actions use danger styling, prompts have labelled inputs with minimum-length validation, and every dialog keeps focus trapped and returns it when closed. This completes the frontend P0 review items.
- **Accessible dialogs and keyboard controls.** Confirmation, command palette, orientation tour, re-authentication, and pulse survey dialogs now move focus inside when opened, trap Tab and Shift+Tab, close on Escape, and restore focus when closed; the orientation tour no longer advances on a global Enter keypress. Instructor invite-code copy, removable course pills, and the Diagnostic Log toggle are native keyboard controls with accessible labels.
- **Privacy and navigation fixes.** Course scoreboards are course-staff only and the learner dashboard no longer shows a peer rank; the command palette opens the evidence notebook at the correct route; workbook cards are keyboard-operable; password visibility buttons have accessible names; and Discover/Impact copy now matches behaviour.
- **Public endpoint limits and shorter sessions.** Public badge, config, event, and shared-portfolio endpoints are rate limited; WebSocket connections accept only single-use tickets; and the default access-token lifetime is now 1 hour with refresh-token rotation.
- **Route concurrency.** Database-only route handlers now run as sync functions in FastAPI's threadpool, so routine page loads and admin actions no longer block the event loop while a RangeBox desktop is live.
- **Sign-in responsiveness.** Argon2 password hashing and verification now run off the uvicorn event loop in login, registration, password reset and change, MFA disable, account deletion, admin user creation/reset, and first-run setup, so a burst of class sign-ins does not stall live RangeBox sessions.
- **Release hardening.** The backend now gates every OpenAPI `/api` route against its authentication dependency or the reviewed public-route allowlist, and legacy startup schema changes run through Alembic (`0083_inline_schema_parity`) before seeding or serving requests.
- **External learning and outside credentials.** The **Career GPS** tab now
  includes a panel for recording self-reported courses, certifications, and
  programs you completed outside the platform. Mapped credentials appear as
  supporting signals in the Career Atlas and Career GPS; they never count as
  verified platform evidence. See
  [External learning and credentials](02_Student_Guide/35_External_Credentials.md).
- **312 lab definitions, 301 with workbooks.** Of those, 264 are in the public
  catalogue, 47 are scoped to an assigned course, and 1 is draft. The catalogue
  includes 20 tracks, including the Space Systems (NTN), Detection, Platform
  Engineering, Network Engineering, Security Operations, and Vulnerability
  Management tracks. The current edition and the content enabled on your server
  decide what you see.
- **Knowledge checks on every track.** The Space/NTN track now has a fallback
  benchmark bank, and the shared certification bank carries 188 items across
  eleven pathways. See
  [Knowledge Checks and Level Quizzes](02_Student_Guide/33_Knowledge_Checks_and_Level_Quizzes.md).
- **Disk and log hygiene.** Disk Management is reachable from the Exercises and
  System health tabs, the System health view shows host disk usage, older
  rollback tags are pruned while the newest rollback per repository is kept,
  and OCR containers use bounded JSON logging (10 MB x 3). See
  [Disk Management](04_Admin_Guide/24_Disk_Management.md).
- **Content quality review.** Administrators can review provisional NICE
  mappings from the Exercise library, open draft or unlisted labs directly, and
  mark mapped items reviewed.
- **Stuck? Ask for help.** Every running exercise carries a help control that
  opens a support ticket for a person without stopping the lab. See
  [Getting Help When You Are Stuck](02_Student_Guide/34_Getting_Help_When_Stuck.md).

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
- Completed a course or certification outside the platform? See
  [External learning and credentials](02_Student_Guide/35_External_Credentials.md).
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
