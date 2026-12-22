# Viewing Your Profile

Open your profile to check your account details, view your certificates and completion record, download a PDF transcript, see your enrolled courses, join a new course, and change your password. The profile is your single account page.

## Opening your profile

Click **Profile** in the sidebar. The page opens with your profile card: avatar, display name, account badges, and completion stats.

<figure markdown>

![Profile page showing the profile card, certificates, track progress, and account sections](img/profile.png)

<figcaption>The profile page shows your avatar and completion summary, your certificates and track progress, your account fields, enrolled courses, and the change password section.</figcaption>
</figure>

## Profile tabs

The profile tabs are shown according to your role and the deployment features.
The core tabs are Overview, Cyber DNA, Learning record, Account, and Security &
privacy. Students also see **Career affinity**; the **Career GPS** and
**Portfolio** tabs appear when the platform returns Career Atlas data, which is
gated by **Advanced DNA Insights** on the server.

| Tab | What it holds |
|---|---|
| **Overview** | Four signals: your next practice step, learning evidence, Cyber DNA class, and recent recognition. |
| **Cyber DNA** | The six-branch skill tree, Cyber DNA traits, practice affinities, career alignment, title collection, and the Momentum and friction panel when enabled. |
| **Career affinity** | The learner-facing Cyber DNA v3 affinity panel (students). |
| **Career GPS** | The Career GPS signal, the 2D position/route/transfer charts, the Career Atlas, and the **External learning and outside credentials** panel. |
| **Portfolio** | Role readiness for a chosen pathway, the professional portfolio, and the competency taxonomy. Shown when Career Atlas data is enabled. |
| **Learning record** | Course achievements, certificates, track progress, and completion details. |
| **Account** | Personal information, account status, Exercise Studio LLM connections (development builds), and course enrolment. |
| **Security & privacy** | MFA, password change, survey consent, AI and career data consents, data export, and account deletion. |

The selected tab is kept in the page URL, so you can bookmark or share a link to
a specific tab without exposing any private data.

## Profile photo

Use **Add photo** under your avatar to upload a profile picture. The browser resizes the image before saving it, so ordinary phone photos work. PNG, JPEG, and WebP images are accepted, up to 10 MB before resizing. Use **Change photo** to replace it or **Remove** to go back to your initials.

## Cyber DNA and titles

Open the **Cyber DNA** tab to see the visual skill tree and your learner
character sheet. The tree has one branch for each Cyber DNA trait, built from
your completed exercises, course participation, and feedback. It shows what you
have practised; it is not a ranking. The branch cards below it repeat the same
evidence in a readable list, with a practical next step for each branch.

!!! tip "Full Cyber DNA guide"
    See [Navigating your Cyber DNA](22_Navigating_Your_Cyber_DNA.md) for the
    branch-by-branch guide, the decay and repair rules, the 40-hour continuing-
    education target, the 30-day trend arrows, and how point size reflects the
    strength of your work.

The six traits are:

<figure markdown>

![Cyber DNA section showing the class card, six branch cards, and the spider chart](img/profile-cyber-dna.png)

<figcaption>The Cyber DNA section shows your current class, activity-based traits, your spider chart, and your equipped title.</figcaption>
</figure>

| Trait | What it reflects |
|---|---|
| Explorer | Breadth across tracks, categories, and labs you have opened |
| Builder | Hands-on completions, time on task, clean solves, and knowledge checks |
| Tester | Authorised offensive testing, exploitation, assessment, and reporting |
| Defender | Defensive, forensics, network-analysis, and OT practice |
| Investigator | OSINT, reconnaissance, traffic analysis, and forensics |
| Leader | Events, courses, badges, advanced labs, and teaching |

Your highest trait becomes your **class**: Pathfinder, Artificer, Assessor,
Warden, Seeker, or Commander. Each trait has a score from **0 to 99** and a tier
from **Unranked** (no activity yet) through Initiate to Master. A branch never
reaches 100: there is always another skill to develop. The numbers describe what
you have practised; they are not a grade or a ranking. Branches also decay
slowly when you stop practising them and recover when you return. See
[Navigating your Cyber DNA](22_Navigating_Your_Cyber_DNA.md).

Below the traits, **Practice affinities** shows where your completed labs point
next. It covers Offensive Security / Penetration Testing, Defensive Security /
SOC, DFIR / Investigation, and Security Leadership / Education. Each card shows
the evidence behind the match and a practical next step. For example, a learner
with several web, exploitation, privilege-escalation, and post-exploitation labs
sees an offensive-security affinity with the evidence listed. This is positive
practice evidence, not a job label, a certification, or permission to test any
system. A learner with no offensive labs sees "No direct evidence yet", not a
negative label.

### Momentum and friction

When Advanced DNA Insights is enabled, **Momentum and friction** appears below
the traits. It compares the recent half of your completed exercises with the
earlier half and highlights where practice is gaining or under friction. It uses
hints, reattempts, time over the exercise estimate, and exercises you started but
did not finish. It is a private review prompt, not a grade. See
[Career Atlas and Momentum](21_Career_Atlas_And_Momentum.md).

### Career Atlas

The **Career GPS** tab maps your six practice branches to career families and the
roles inside them. Each family is a node on a skill tree: **Unlocked**, **One
step away**, or **Locked** from your practice evidence. Select a node to read its
role ladder, next practice step, and salary lens. The Canada/US switch changes
the salary region only. Salary bands are national planning ranges from public
labour-market data, not offers or predictions. See
[Career Atlas and Momentum](21_Career_Atlas_And_Momentum.md).

The **Career alignment** card maps your current class to a certification path
using the same track guidance as the certification panel. The roadmap link opens
Paul Jerimy's Security Certification Roadmap. Treat it as guidance, not an
official mapping. The [Career and certification resources](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/CAREER-AND-CERTIFICATION-RESOURCES.md)
page lists additional external practice and learning references. Those links are
references only; their content is not copied into the platform.

### External learning and outside credentials

The **Career GPS** tab also contains **External learning mapped to your Career
GPS**. Use it to record courses, certifications, programs, or training you
completed outside the platform. A mapped credential is a self-reported
supporting signal: it can add a small bounded contribution to a mapped career
family and a mapped competency, but it never counts as verified platform
evidence, a held competency, or a hiring signal. You can record a curated
opportunity or a custom credential, edit it, or delete it with an inline
confirmation. See
[External learning and credentials](35_External_Credentials.md).

Achievements also unlock cosmetic **titles**. Open **Title collection**, choose
an unlocked title, and select **Equip**. Select **Clear** to return to your class
title. Hidden titles show as **Secret title** until you unlock them.

### Portfolio

The **Portfolio** tab answers a specific question: "I want to become a SOC
Analyst. What do I have, what comes next, and what can I show?" It contains three
panels:

- **Role readiness** lets you pick a target pathway. It shows the skills you
  already have, the skills you are building, the gaps, the next workbooks, the
  capstone, aligned certifications, and the evidence an employer can review.
- **Professional portfolio** is the printable evidence record with a portfolio ID.
- **Competency taxonomy** shows every domain, category, and competency, the
  assessment score across five dimensions, and whether a competency is validated
  or provisional.

The **Career GPS** tab also contains the **Cybersecurity GPS**, which combines your
practice evidence, recent growth, and a few optional questions to suggest
directions. The questions are optional and are never saved. The GPS signal badge
shows whether your practice is active or fading, and names domains you have
worked in before as fading interest signals.

Readiness is a curriculum-coverage estimate, not a grade or a hiring prediction.
The platform does not track employment outcomes. Every panel labels missing
evidence instead of showing a zero. See
[Career readiness and the Cybersecurity GPS](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/CAREER-READINESS-AND-GPS.md).

## Career profile exports

The Cyber DNA tab offers two career-profile downloads:

- **Download career profile (Markdown)** for a portable text summary.
- **Download career profile (printable HTML)** for a print-ready copy.

Both contain your Cyber DNA, learning evidence, reflection questions, and
external resource links. When Advanced DNA Insights is enabled, they also include
the Momentum section, the Career Atlas, the role ladders, and the salary source
notes. They are separate from the **Download PDF** transcript on the Learning
record tab. Career profiles are conversation aids, not job labels,
certifications, or salary promises. The export is logged for accountability and
is not shared with anyone automatically.

Your DNA updates as you complete labs and earn badges. A new account starts as a
Recruit; open an exercise to begin.

## Certificates and completion

The **Certificates & completion** section lists every certificate you have earned. Each card opens that level's printable certificate. The section also shows:

- **Track progress** with a bar and per-level completion pills. A check mark marks a level where you earned a certificate.
- **Completion details**, an expandable table of every completed exercise with its completed date, attempts, and hints used.
- **Course achievements** earned in your enrolled courses, including the
  range-wide learning-hour badges.
- **Secret badges** when you click **Show secret badges**. The switch is
  remembered on your account and can be turned off again.

## Downloading a PDF transcript

Click **Download PDF** at the top of the certificates section. The PDF contains your display name and account details, completion totals, every certificate ID, track progress, every completed exercise, and your course achievements. The file downloads as `SWOCTS-Cyber-Range-Transcript-<username>.pdf`.

## Account Information

The Account Information grid shows:

| Field | Meaning |
|-------|---------|
| Username | Your login name |
| Email | The address on your account |
| Account Status | Approved or Pending |
| Account Active | Whether your account is enabled |
| Registration Date | When you registered |
| VPN Registered | Yes or No, whether your VPN peer is set up |
| Role | Student, Instructor, or Admin |

## Course Enrollment

The Course Enrollment section holds a join by code form and your Courses list. You can join a course here exactly as on the Courses page. See [Joining a Course](12_Joining_a_Course.md).

## Change Password

A Change Password section is embedded on the profile page. For the full procedure and the password rules, see [Changing Your Password](17_Changing_Your_Password.md).

!!! note "VPN Registered field"
    The VPN Registered field reads Yes only after you download your VPN config and your peer registers. If it reads No, download your config. See [Connecting via VPN](05_Connecting_via_VPN.md).

!!! tip "Account Status Pending"
    A new account shows Account Status as Pending until an admin approves it. While pending, you cannot launch labs. Approval is required once, after registration.
