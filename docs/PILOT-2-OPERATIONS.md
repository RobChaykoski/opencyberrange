# Pilot 2 operations

The technical work is not the risk in Pilot 2. These are the operational items
that decide whether a stranger succeeds without the operator in the room. Fill
the bracketed values before the first session.

## 1. Support plan

| Item | Value |
|---|---|
| Primary channel | [support email] |
| Secondary channel | [chat/community channel] |
| Pilot support hours | [hours, timezone] |
| First response target | [e.g. 4 working hours; 1 hour for critical] |
| Broken-lab escalation | [who, how, expected fix window] |
| After-hours behaviour | A learner who reports at 21:00 gets an acknowledgement that names when they will hear back, and a link to the known-issues page so they can tell whether it is them or the platform. |

The exercise workspace must carry a **Report an issue** control that captures
lab, exercise, step, and what the learner saw. Support without a way to report
from the point of failure becomes "email Rob", which does not scale.

It also carries **Stuck? Ask for help**: a support journey ticket (SUP-000123)
that emails the operator and appears in Admin → Support. Claim the ticket before
working it and resolve it with a note. The queue is the durable record; mail is
best effort. A claim held by another administrator returns `409`. See
`docs/JOURNEY-TICKETS.md` and the manual page
[Learner Support Queue](../Manual-Lite/04_Admin_Guide/31_Learner_Support_Queue.md).

Record the **first response** and the **resolution** time per ticket. The
difference between them is the support load; the step named most often is the
onboarding defect.

## 2. Communications

Four messages, each with a single purpose:

- **Invitation** — purpose, time commitment, what is being tested, privacy
  statement, and that feedback is voluntary.
- **Welcome** — login link, "start here" link, support contacts, and the
  one-sentence rule: work in the browser desktop.
- **Completion** — thanks, survey link, what happens next.
- **Closeout** — what we found, what changed, invitation to stay involved.

Templates live with the release deliverable; variables are the pilot dates,
links, and support contact.

## 3. Severity before launch

| Severity | Definition | Response |
|---|---|---|
| Critical | Cannot register, log in, launch a lab, access the workbook, or submit a flag | Fix before expanding the pilot |
| High | Can continue, but the experience is degraded (wrong instructions, broken screenshot, misleading hint) | Fix before Release 7 |
| Medium | Workaround exists | Schedule remediation |
| Low | Cosmetic | Backlog |

Severity is assigned by impact on the golden path, not by how loudly it was
reported.

## 4. Recovery tests

Test each of these deliberately; learners do all of them by accident:

| Event | Expected behaviour |
|---|---|
| Broken VM | Relaunch gives a clean environment; completed flags are kept |
| Lost or closed tab | The session survives; reopening returns to the same exercise |
| Expired session | A clear notice, completed work preserved, one relaunch action |
| Browser refresh mid-lab | No duplicate completion, no lost flag |
| Network interruption | Reconnect resumes; no false "submitted" |
| Logout and return | Progress and evidence intact |

## 5. Golden path regression

Every release, from a fresh account: register → log in → open exercise one →
launch → find workbook → first action → first flag → submit → badge → progress
updated → survey shown. This is the release's most important regression test and
belongs in the release checklist.

Also check the two surfaces that fail silently: the workbook must render
styled with its images (not raw text), and a pasted command must reach the
terminal without an "unsafe paste" dialog.

## 5a. Lab image freshness

Lab images are built from the repository, not from the platform image, and they
persist across deploys. A lab code change therefore keeps running the previous
image until someone rebuilds it. That is how `ai-1-2` served a target that
refused the workbook's own prompt while its test expected it to pass.

`deploy-inplace.sh` now runs `prebuild-labs.sh --changed --parallel 2` in the
background after a deploy. Check `/tmp/ocr-lab-prebuild.log` for the result.
Before teaching a lab, confirm its image was rebuilt after the last change to
the lab directory or any shared build context. Building an image does not touch
running containers; relaunch the lab to pick it up.

## 6. Day 2 validation

First-lab completion is necessary but not sufficient. Track:

- first login → second login;
- first exercise launch → second exercise launch;
- first completion → second completion.

Report the conversion between each pair. A learner who completes once and never
returns is an onboarding success and a retention failure.

`scripts/pilot-metrics.py` prints the funnel and the fresh-eyes gate after each
session. Read the fifteen-minute count and the gate, not the launch count. The
report also lists support tickets, so the queue and the funnel can be compared.

## 7. Privacy and data checks

Before the pilot, verify from a learner account: account deletion, evidence
export (including a refusal when consent does not allow the purpose), consent
withdrawal, analytics opt-out, and that the privacy statement matches the live
behaviour. School boards ask these first.

## 8. Instructor kit

A short pack: quick start, suggested pathways, common learner issues, exercise
durations, and prerequisites. It keeps future adoptions from depending on a
walkthrough call.

## 9. Known issues

Publish a short list before invitations: browser-specific issues, email
verification delay, mobile limitations, labs that need a desktop browser.
Update it during the pilot; it prevents duplicate reports and signals honesty.

## 10. Outcome → action

| Outcome | Action |
|---|---|
| All goals met | Proceed to the broader public pilot |
| Minor onboarding issues | Two-week remediation |
| Low completion rate | Onboarding redesign before anything else |
| Stability issues | Infrastructure sprint |
| Content issues | Workbook review cycle |

## 11. Fresh-eyes test (do this first)

Recruit 3–5 people who have never seen OpenCyberRange, do not know the operator,
and have basic computer skills. Say only: *"Create an account and complete the
first exercise."* Then stay silent.

Write down every question, every pause longer than 30 seconds, and every wrong
turn. Do not help. A question asked aloud is a help defect, not a learner defect.

Pass: at least 4 of 5 finish inside 15 minutes with no help. If not, fix the
words before touching the code.

## Ownership

| Item | Owner | Ready |
|---|---|---|
| Support channels and hours | | ☐ |
| Report an issue control | | ☐ |
| Communications templates | | ☐ |
| Recovery test pass | | ☐ |
| Golden path in release checklist | | ☐ |
| Day-2 tracking query | | ☐ |
| Privacy checks | | ☐ |
| Instructor kit | | ☐ |
| Known issues page | | ☐ |
| Fresh-eyes sessions booked | | ☐ |
