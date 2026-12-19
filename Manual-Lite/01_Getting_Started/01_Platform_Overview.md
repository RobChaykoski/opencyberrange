# Platform Overview

SWOCTS Cyber Range is a browser-based platform for running hands-on cybersecurity labs. You launch an isolated lab environment, open the browser-delivered **RangeBox** desktop to reach its targets, solve a challenge, and submit a flag to prove you finished. Direct VPN access to lab networks is optional for advanced, explicitly authorized learners. Read this page when you want to understand which role you hold and which parts of the platform you can reach.

## Who uses the platform

The platform has three roles. Your role decides which sidebar sections you see and which actions you can take.

| Role | What you do | Where you spend most time |
| --- | --- | --- |
| Student | Launch labs, work in RangeBox, submit flags, track progress, join courses | Exercises, Courses, RangeBox |
| Instructor | Manage your own courses, share invite codes, monitor students, generate reports | Instructor section, your course pages |
| Admin | Approve accounts, manage users and exercises, configure the platform, run monitoring | Admin section |

An admin creates the first account during setup and approves every account that registers afterward. See [First-Time Setup](03_First_Time_Setup.md) and [Registering an Account](04_Registering_an_Account.md).

## How a lab works

You browse a catalog of exercises, launch one, and the platform builds a private network of containers for you. You open the in-browser RangeBox desktop (the default) and work the challenge from the terminal or desktop inside it, then submit a flag in the format `OCR{...}`. Direct VPN access from your own machine is optional for advanced, explicitly authorized learners. A correct flag stops and tears down the lab automatically. Only one lab session runs at a time.

The diagram below shows the path from browsing to a finished lab.

```mermaid
flowchart LR
  A[Browse exercises] --> B[Launch a lab]
  B --> C[Open RangeBox]
  C --> D[Work the challenge]
  D --> E[Submit OCR flag]
  E --> F[Lab stops and tears down]
```

For the full sequence and timing rules, see [Lab Lifecycle Overview](../06_Lab_Workflow_Reference/01_Lab_Lifecycle_Overview.md) and [Time Limits and Expiration](../06_Lab_Workflow_Reference/05_Time_Limits_and_Expiration.md).

## The interface at a glance

The interface is a left sidebar plus a main content area. There is no top navigation bar. The sidebar groups its links into sections, and you only see the sections your role allows.

<figure markdown>

![Student dashboard with the left navigation sidebar](img/navigation-sidebar.png)

<figcaption>The left sidebar carries all navigation; the main area shows the active view.</figcaption>
</figure>

The sidebar sections and the roles that see them:

```mermaid
flowchart TB
  Student --> WS[Workspace]
  Student --> LE[Learn]
  Student --> TL[Tools]
  Student --> PR[Your progress]
  Student --> EX[Explore]
  Instructor --> WS
  Instructor --> LE
  Instructor --> TL
  Instructor --> PR
  Instructor --> EX
  Instructor --> TE[Teaching]
  Admin --> TL
  Admin --> GV[Governance]
  Admin --> AD[Administration]
  Admin --> OP[Operations]
```

Workspace, Learn, Tools, Your progress, and Explore are visible to learners and
instructors. Teaching appears for instructors. Administrators work from Tools,
Governance, Administration, and Operations rather than a second copy of the
learner menu. The user manual under Resources is visible to everyone.

For a guided tour of every sidebar item, see [Navigating the Interface](06_Navigating_the_Interface.md).

## Training streams

The platform ships with seven training streams:

| Track | Focus |
|-------|-------|
| Windows Penetration Testing | Windows enumeration and service exploitation |
| Linux Fundamentals | Linux services, SSH, privilege escalation, and pivoting |
| Web Application Security | Web reconnaissance, injection, traversal, and API testing |
| Network Security | Traffic analysis, protocol attacks, firewalls, and exfiltration |
| Malware Analysis | Safe triage, reversing, C2 traffic, and document analysis |
| OT/ICS Security | Modbus and operational-technology protocols |
| AI Hacking | Prompt injection, jailbreaks, data exposure, and AI agent abuse |

The **AI Hacking** stream currently includes the beginner module **AI Security
Foundations**. Its later levels are defined in the curriculum and become visible
as their labs are published.

## Profile and completion records

Your profile is the record of your work, not only a settings page. It shows your
avatar, display name, completion totals, earned certificates, track progress,
completion details, and course achievements. You can also download a PDF
transcript of the same record.

The certificate and transcript rules are covered in
[Viewing Your Profile](../02_Student_Guide/16_Viewing_Your_Profile.md). Progress
appears on the dashboard, Exercises hub, track pages, course progress and feedback,
and profile.

## RangeBox and optional advanced VPN

Lab targets live on private networks you cannot reach directly. Start with RangeBox:

1. **RangeBox (default):** open the in-browser desktop from the exercise panel. It already sits on the lab network, so no client install or tunnel setup is needed. This is the standard path for beginners and most learners.
2. **Direct VPN (optional advanced):** install a WireGuard client on your own machine and import your config only if your instructor approves direct lab-network access as an advanced option. See [VPN Overview](../05_VPN_Setup_Guide/01_VPN_Overview.md).

!!! tip
    You do not need to configure a VPN to complete standard labs. RangeBox lets you work from any browser, and its terminal runs the course tools inside the exercise network.

## Exercise workspace

When a RangeBox-enabled lab starts on a laptop or desktop, the exercise opens in
a combined workspace: the RangeBox desktop on the left, the scenario, targets,
and flag form on the right, and the workbook in a framed pane along the bottom.
Use **Expand** to give the workbook more room, or **Open in new tab** to move the
RangeBox or workbook into its own tab.

Phones and VPN-only labs keep the stacked exercise panel. On a phone, use the
section jump bar to move between the briefing, targets, flag, and hints.

## What comes next

- Confirm your machine can run the platform: [System Requirements](02_System_Requirements.md).
- Create your account: [Registering an Account](04_Registering_an_Account.md).
- Sign in: [Logging In](05_Logging_In.md).
