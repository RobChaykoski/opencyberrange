# Admin Panel Overview

The Admin Panel is the operator console for the platform. You open it to approve accounts, manage exercises, monitor live lab sessions, manage VPN peers, and change platform settings. Open it whenever you administer the range rather than play as a student.

!!! note "Edition limits"
    The edition default is one privileged account, the administrator who also
    owns and manages courses, and up to five active courses at a time. To add
    more instructors or administrators, raise **Maximum Privileged Accounts** in
    **Admin -> Settings -> Security**; set it to 0 for unlimited. Student
    accounts are unlimited. Archive a course to free a course slot.

## Prerequisites

- An account with the admin role. See [Logging In](../01_Getting_Started/05_Logging_In.md).

## Where the Admin Panel lives

The Admin Panel is reached at `/admin`. Sign in as an admin, then open the
**Administration** section of the left sidebar. The sidebar groups the admin
links into:

- **Administration:** Users, Course catalogue, Exercise library, Evidence review.
- **Operations:** Sessions & activity, Reports & analytics, Surveys, System
  health, Platform settings, and the **Support** queue inside Platform
  settings.

Tools, Governance, and Resources are separate sections. There is no top
navigation bar; you move between areas from the sidebar.

The Admin Panel opens on the **Needs attention** tab. Each admin tab link sets a
`?tab=` value on the `/admin` route and swaps the main area, so Users is
`/admin?tab=users`, Sessions & activity is `/admin?tab=monitoring`, and so on.
The manual pages in this guide are task oriented, so several of them describe
controls that live under the same tab.

**Reports & analytics** is the exception: it opens the separate `/reports` page rather than a tab inside `/admin`. The Admin Panel keeps its current tab while you review reporting, and the Report link is highlighted in the sidebar. See [Reporting and Analytics](28_Reporting_And_Analytics.md).

Cyber DNA and the in-browser RangeBox have their own operational reference,
including the formula version, per-branch decay, continuing education, noVNC
quality controls, the text-only clipboard guard, and the pop-out workspace. See
[Cyber DNA and RangeBox Operations](29_Cyber_DNA_And_RangeBox.md).

<figure markdown>

![Admin Panel Needs attention tab with shortcut cards and the left sidebar for navigation](img/admin-panel-overview.png)

<figcaption>The Admin Panel opens on the Needs attention tab, with shortcut cards to pending approvals, locked accounts, active labs, security, system health, and content quality.</figcaption>
</figure>

## Stat cards

The top of the panel shows stat cards that summarize platform state:

| Card | Shows | Click action |
| --- | --- | --- |
| System / Firewall / Security | Health rollup; reads "Checking..." until health loads | Opens System health |
| Pending | Count of accounts awaiting approval | Opens the Pending list |
| Locked | Count of locked accounts | Opens the Users tab |
| Active Exercises | Count of running lab sessions | Opens Sessions & activity |
| VPN Peers | Count of registered WireGuard peers | Opens Sessions & activity |

The Pending card is the only way to reach the pending list; there is no separate sidebar link for it. See [Approving New Users](02_Approving_New_Users.md).

## Tab and sub-tab map

The Admin Panel groups every operator task under ten tabs in five groups:
Overview, People, Learning, Operations, and Configuration. Some tabs hold
sub-tabs or sub-views; Disk Management is a modal reachable from the Exercise
library and System health tabs. The map below shows which tab holds each task
this guide covers.

```mermaid
flowchart TD
  A[Admin Panel /admin] --> ATT[Needs attention tab]
  A --> U[Users tab]
  A --> P[Pending list]
  A --> E[Exercise library tab]
  A --> Q[Content quality tab]
  A --> M[Sessions & activity tab]
  A --> C[Course catalogue tab]
  A --> SEC[Security tab]
  A --> SET[Platform settings tab]
  A --> SYS[System health tab]
  A --> R[Reports & analytics page]

  ATT --> ATT1[Pending approvals, locked accounts, active labs, security, system, quality]
  U --> U1[Create, edit, unlock, disable, delete users]
  U --> U2[Import / Export users]
  P --> P1[Approve or reject registrations]
  E --> E1[Manage exercises and NICE provisional queue]
  E --> E2[Tracks and Levels]
  E --> E3[Disk Management modal]
  Q --> Q1[Competency contract coverage]
  M --> M1[Sessions]
  M --> M2[VPN Peers]
  M --> M3[Activity Log]
  SEC --> SEC1[Events, break-glass, service identities, roles]
  SET --> S1[General, Security, Exercises, VPN, Email, Features]
  SET --> S2[Achievements, Question banks, Support]
  SYS --> SY1[Health, backups, integrity, metrics, stress, Disk Management]
  R --> R1[Cross-course signals and exports]
  R1 --> R2[Open a course Analytics tab]
```

## Reports and analytics

The **Reports & analytics** page gives you the cross-course view of teaching
health. It sits outside the Admin Panel tabs and opens at `/reports`.

- Summary cards: courses, learners, learning hours, pulse responses, exercise
  feedback, and red/amber/green signal counts.
- A course table with completion, abandonment, learning, feedback, confidence,
  pulse, and signal reason per course.
- A Cyber DNA radar for exercise coverage across the five Skill DNA branches,
  with an all-courses or single-course scope selector.
- Trending topics from optional pulse surveys.
- CSV and PDF export, each requiring a reason of at least five characters. The
  reason is written to the audit log.

Administrators see every active course. Instructors see only the courses they
own. The page is a teaching signal, not a learner ranking. Follow a course link
to the **Analytics** tab for the per-exercise evidence. See
[Reporting and Analytics](28_Reporting_And_Analytics.md) for the full walkthrough.

## Support at a glance

The **Support** queue under Platform settings holds the requests learners send
with **Stuck? Ask for help**. It is the durable record; the email notification is
only a prompt. Claim a ticket before working it, then resolve it with a short
note. See [Learner Support Queue](31_Learner_Support_Queue.md).

The **Exercise library** tab also shows the **NICE coverage** panel and
**Provisional review queue**. Use **Open** to load a draft or unlisted lab by id,
then **Mark reviewed** when the provisional mapping is correct. Rows with no
mapping show **Seed a mapping first** instead of a failing review button. See
[Managing Labs](08_Managing_Labs.md).

## Users tab at a glance

The Users tab (`?tab=users`) shows one row per account:

| Column | What it shows |
| --- | --- |
| User | Masked username and an active/inactive dot |
| Email | Masked address |
| Role | Admin, Instructor, or Student |
| Status | Active, Pending approval, Locked, or Disabled |
| Last sign-in | A relative label such as `5 min ago` or `Never`; hover for the exact local time |
| VPN | Whether a WireGuard peer is registered |
| Actions | View details, unlock, approve, edit, enable/disable, delete |

The toolbar above the table lets you:

- search by name, username, email, student ID, or organization;
- filter by status and role;
- filter by last sign-in: today, last 7 days, last 30 days, or never;
- filter by VPN registration;
- sort by needs-attention first, newest or oldest sign-in, username, or newest
  account;
- see the visible result range and clear every filter at once.

Filters compose. If a combination has no matches, the table shows an empty state
with a **Clear filters** action. Pagination returns to page 1 when a filter
changes.

### Import / Export Users

The Users tab includes an **Import / Export Users** panel:

- **Export accounts** downloads a portable JSON file. Enter a reason first; the
  reason is written to the audit log. Enable avatars only when they are needed.
- **Import accounts** accepts a file from this or another installation. Use
  **Preview** first, then **Import**. Existing usernames are skipped unless
  **Update existing usernames** is enabled.
- Password hashes travel so imported users keep their existing password. MFA,
  trusted devices, VPN keys, sessions, and learning progress are not included.
- Existing administrators are never overwritten by an import, including the
  administrator performing it.

See [Migrating Users](26_Migrating_Users.md) for the full procedure.

!!! note "Last sign-in is recorded on successful login"
    An account that has never signed in shows `Never`. The relative label is a
    quick scan; hover the cell to see the exact timestamp in the timezone
    configured for your admin account.

## Legacy deep links

Older bookmarks still resolve. The following query values redirect to the current location:

| Old link | Resolves to |
| --- | --- |
| `?tab=sessions` | Sessions & activity, Sessions sub-tab |
| `?tab=vpn` | Sessions & activity, VPN Peers sub-tab |
| `?tab=activity` | Sessions & activity, Activity Log sub-tab |
| `?tab=labs` | Exercise library, manage view |
| `?tab=curriculum` | Exercise library, Tracks and Levels view |

!!! note "Privacy mode masks identities"
    Privacy Mode masks usernames and emails in the Users table and any roster,
    session, or activity view. Administrators start with masking on by default
    (the platform default is configurable under **Platform settings ->
    Security**); instructors start with it off unless they turn it on. An
    explicit per-browser choice always wins. Hover or focus a masked value to
    reveal it.

!!! tip "Health card reads Checking..."
    A health card that reads "Checking..." has not finished its first poll. Give it a moment, or open System health directly from the card.
