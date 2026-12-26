# CyberTitan partnership proposal

| | |
|---|---|
| Status | **Draft for discussion** — no agreement, no commitment |
| Audience | ICTC / CyberTitan program team |
| Prepared | 5 December 2026 |
| Owner | Platform lead |
| Related | [ICTC skills taxonomy](research/ICTC-SKILLS-TAXONOMY.md), [Consolidated review](reviews/CONSOLIDATED-REVIEW-2026-12-05.md) |

## The ask

Use SWOCTS Cyber Range (powered by OpenCyberRange) as the **practice and
assessment layer** for CyberTitan teams, starting with one season and one
cohort, under ICTC's existing program umbrella. ICTC stays the program owner and
the applicant of record for any federal funding; the platform supplies the range,
the lab content, and the reporting.

This complements CyberPatriot, it does not replace it: CyberTitan teams must
still register and compete in CyberPatriot to reach the National Finals.

## Why the fit is real

| CyberTitan characteristic | OCR capability | Evidence |
|---|---|---|
| CyberPatriot-lineage Windows and network defence | Windows, Active Directory, and network tracks with hands-on labs | 230 labs / 14 tracks; `windows-11-*` AD series; network track |
| Classroom answer-sharing defeats static exercises | Per-session flag rotation and evidence-based grading | 156 labs rotate per session; 74 keep static flags; `audit_flag_exposure.py --fail-on-leaks` reports 0 leaked answers |
| Educators are subject generalists, not security engineers | Workbook, lab briefs, hints that name the phase and evidence rather than the answer | 219 workbook-mapped labs; instructor kit; answer-key-free hints |
| Middle and secondary students | Age-neutral Beginning Cybersecurity pathway | 18 labs, levels 1-4, age-inclusive gate |
| Teams run in schools with variable connectivity | Single-host, offline-capable deployment with a local wiki | One modest box; no cloud dependency; offline tooling |
| Program reporting to funders | Evidence records, completion analytics, quarterly-capable metrics | Evidence engine, Cyber DNA, `scripts/pilot-metrics.py` |
| Minors' data must stay protected | Self-hosted, minors excluded from analytics by default, privacy gate in CI | `docs/PRIVACY-AUDIT.md`; `audit-privacy-exclusions.py` |

What ICTC brings that OCR does not have: a national educator network, an
established October-to-May season, a CSE-backed reputation, a sponsor roster
(CSE, ChatterHigh, NRC, Mastercard, Cyber Alberta, Field Effect), and **more than
three consecutive years of K-12 delivery** — the eligibility history a funder
asks for and a new platform cannot manufacture.

## What the pilot looks like

One season, one cohort, roughly 90 days:

- **Reach:** 5 teams × up to 6 students (≤30 learners) and 2-3 educators, drawn
  from schools already registered for CyberTitan.
- **Content:** six labs total — four modelled on the two CyberTitan challenges
  (the Network Security Challenge: find and fix Windows and Linux vulnerabilities
  while keeping services running; the Cisco Networking Challenge: network
  configuration and fault-finding) — plus two learner-choice labs from the
  Beginning pathway. The grading should reward remediation that preserves the
  service, not just a flag, to match how the competition scores teams.
- **Support:** one 60-minute educator onboarding session and a printed lab guide.
- **Measurement:** time from launch to first flag, completion rate, time on task,
  educator preparation time, and a short learner/educator survey.
- **Success criteria:** ≥70% of assigned labs completed; ≥50% of learners finish
  a lab within 30 minutes of first launch; educator preparation ≤30 minutes per
  lab; zero learner records leave the host.

The pilot is deliberately small. Its job is to produce credible delivery numbers
for a funder conversation, not to prove national scale.

## Funding reality

CanCode phase 5 **closed on 6 August 2026**; funded projects run to 31 March
2028. There is no open intake to apply to today, and OCR is not currently
eligible on its own: no incorporated not-for-profit, no audited financial
statements, and no three-year delivery record.

That leaves three workable models:

| Model | What it means | Fit |
|---|---|---|
| A. Sub-agreement under an ICTC-led project | ICTC remains lead applicant and holds the contribution agreement; OCR delivers a defined scope | Cleanest funder story, needs an active ICTC project |
| B. Paid pilot from program budget | ICTC pays a fixed pilot fee from existing program funds | Fast, produces evidence, no funder approval needed |
| C. In-kind pilot with a joint case study | Both sides contribute; OCR gains reference data, ICTC gains a differentiator | Lowest friction, weakest revenue |

Recommended: **B or C now, A for the next intake.** A pilot this season
generates exactly the artifacts a future application needs — delivery counts,
educator professional-development hours, reach by underrepresented group,
instructor representation, and a self-sustainability narrative.

## What OCR must fix before it can be a credible partner

Being explicit about this is part of the proposal:

1. **Entity and books.** Incorporate the not-for-profit; two years of audited
   statements. This gates direct applications, not the partnership.
2. **French.** No French locale ships today. CyberTitan is national and official
   languages are assessed; student-facing Beginning pathway materials are the
   minimum.
3. **Responsible-AI module.** Prompt-injection labs exist, but there is no
   "use AI safely" teacher module, and AI receives special weight in CanCode
   merit.
4. **Fresh-eyes onboarding.** The Pilot 2 gate is 0/10; the first three learner
   sessions should drive the onboarding fix before a partner cohort sees it.
5. **Trademark check.** Confirm with ICTC how "CyberTitan practice environment"
   may be described publicly, given CyberTitan's CyberPatriot lineage.
6. **Service-preserving assessment.** Current grading is flag-based. A
   "fix the vulnerability without breaking the service" check, which is how
   CyberPatriot scores teams, would be new work. Scope it as a pilot deliverable
   rather than presenting it as a shipped capability.

## Asks

1. A named program contact and a 45-minute call in the next two weeks.
2. A decision on model A, B, or C.
3. Two or three educator advisors for the pilot cohort.
4. Confirmation of the branding and competition-rule constraints.
