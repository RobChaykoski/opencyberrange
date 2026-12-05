# Instructor workflow guide

A practical runbook for teaching with the platform. It assumes the deployment is
healthy (`/health` green, catalogue populated) and that you hold the instructor
role.

Related: [Instructor analytics](INSTRUCTOR-ANALYTICS.md),
[Instructor implementation kit](INSTRUCTOR-IMPLEMENTATION-KIT.md),
[Training instructor guide](TRAINING-INSTRUCTOR-GUIDE.md).

## Before the term

| Step | Where | Notes |
|---|---|---|
| Confirm catalogue | Catalogue | Tracks and labs visible to your role; a missing lab is a visibility or course-scope issue, not a content gap |
| Create the course | Courses → New | One course per section keeps analytics and exports clean |
| Set the term dates | Course settings | Drives the reporting window |
| Choose tracks and labs | Course → Labs | Assign a subset, not the whole catalogue; a term is 8–12 labs deep, not 200 |
| Add co-instructors and TAs | Course → Staff | TAs see only their course; they cannot administer the platform |
| Prepare the workbook links | Course → Workbook | Learners open the chapter from the lab panel |

## Week 0: the first session

1. **Walk one lab end to end** on the projector: launch, read the objective,
   open the workbook, submit a flag, open the evidence form.
2. **Show the support route**: the `Stuck? Ask for help` ticket, not a group chat.
3. **State the AI and collaboration rule** and the evidence requirements; the
   rubric grades the method, not just the flag.
4. **Ask learners to confirm their profile** — display name, timezone, and
   accessibility preferences. Wrong timezone makes every timestamp look wrong.

## The weekly loop

| When | Action | Signal to watch |
|---|---|---|
| Before class | Open **Course health** | Completion rate, abandonment, hint pressure |
| During class | Watch **Exercise diagnostics** | Which step stalls the cohort; that is where to teach |
| After class | Open the **coaching queue** | Learners who need a conversation, not a grade |
| Weekly | Review evidence submissions | Accept, return with a reason, or request a resubmission |
| Weekly | Check the **support queue** | Unanswered tickets are the strongest churn predictor |

Cohorts below the configured minimum are suppressed, not reported as zero. An
empty panel usually means "not enough evidence yet", not "nobody did the work".

## Assessment and evidence

- A flag proves completion; **evidence proves method**. Both are recorded.
- Grade against the rubric shown in the evidence view; it names the dimensions
  (knowledge, execution, troubleshooting, documentation, communication).
- Return rather than reject when the artifact is thin: give one specific gap and
  one example of what good looks like.
- Certificates issue on the defined requirements. Do not promise a certificate
  the course does not configure.
- Exports (CSV/PDF) are instructor-only and are audited. Learners who identify as
  under 18 are excluded from analytics exports by default; import those records
  separately if your institution requires them.

## End of term

1. Export the gradebook and confirm it matches the course roster.
2. Review the cohort report: what moved, what did not, what to change.
3. Archive the course rather than deleting it; archived courses keep their
   evidence and leave the active list.
4. Record the term's friction points; they become next term's onboarding notes.

## Support and escalation

- **Lab will not launch** → check the session panel; if the target is unhealthy,
  open a ticket with the lab slug and time.
- **Flag rejected** → re-read the exact objective; flags are case-sensitive.
- **Evidence not visible to the learner** → confirm submission status; returned
  items stay visible with the reason.
- **Cohort looks empty** → check the course dates and enrolment before assuming a
  data problem.

## What not to do

- Do not put real learner data, screenshots, or credentials into tickets.
- Do not share flags or workbook answers in class channels; rotation exists
  because sharing happens.
- Do not use the platform as a public portfolio; there is no public learner
  profile by design.
