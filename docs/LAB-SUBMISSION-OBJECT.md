# Lab submission object

Status: **soft-gate rollout.** Implemented across **44 labs** (15 December
2026), starting from the three pilot labs
`beginning-cybersecurity-2-5-rangebox-log-review`,
`beginning-cybersecurity-3-1-rangebox-log-detective`, and
`software-security-3-4-negative-tests-and-evidence`. A further 33 labs whose
existing assessment criteria already required a non-flag finding, report, or
evidence artifact now opt in with `analyst_finding_required: true`. The
remaining labs stay flag-only until they opt in or carry a reviewed opt-out
reason.

Every lab review in `CURRICULUM-REVIEW-BACKLOG.md` converges
on this: the automated tests prove the sample is solvable, but nothing collects
or grades the reasoning the lab claims to teach.

## Principle

Separate two outcomes that are currently conflated:

| Outcome | Evidence | Grading |
|---|---|---|
| Sample solvable | Automated `test.steps` | Machine, pass/fail |
| Learner assessed | Notebook, timeline, findings, detection, mapping | Instructor rubric |

A learner can hold a valid flag and an incomplete assessment. The UI and the
gradebook must show both. Automated tests keep their current role but are
labelled **"sample solvable"**, not "completed".

## Data model

`lab_submissions`

| Column | Type | Notes |
|---|---|---|
| `id` | int PK | |
| `user_id` | int FK | |
| `lab_id` | int FK | |
| `session_id` | int FK, nullable | ties the artifact to a lab run |
| `status` | enum | `draft`, `submitted`, `graded` |
| `verdict` | string, nullable | e.g. `phishing`, `production-host`, `critical` |
| `confidence` | enum, nullable | `low`, `medium`, `high` |
| `notebook_json` | text | finding, evidence, alternative explanation, recommended response |
| `timeline_json` | text | `[{time, event, evidence}]` |
| `findings_json` | text | `[{finding, severity, evidence}]` |
| `detection_text` | text | Sigma / Suricata / Zeek |
| `attack_mapping_json` | text | `[{tactic, technique, objective, impact}]` |
| `submitted_at` | datetime | |
| `graded_by_id` | int FK, nullable | |
| `graded_at` | datetime, nullable | |
| `score` | int, nullable | 0–100 |
| `feedback` | text, nullable | |

One row per learner per lab; resubmission overwrites the draft and increments an
attempt counter.

## What a lab requires

Driven from existing `lab.yaml` fields, no new schema keys:

- `evidence_required` selects the required sections (`artifact`, `timeline`,
  `interpretation`, `report`, plus future `detection_rule`, `attack_mapping`).
- `report_questions` become the notebook prompts.
- `analyst_finding_required: true` makes the notebook mandatory.
- `assessment_criteria` become the instructor rubric rows.

Labs without `analyst_finding_required` keep the current flag-only behaviour, so
this is opt-in per lab and backward compatible.

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/labs/{lab_id}/submission` | current learner draft/result |
| `PUT` | `/api/labs/{lab_id}/submission` | save draft |
| `POST` | `/api/labs/{lab_id}/submission/submit` | validate required fields, mark `submitted` |
| `GET` | `/api/admin/labs/{lab_id}/submissions` | instructor queue (tenant-scoped) |
| `POST` | `/api/admin/submissions/{id}/grade` | score, feedback, `graded` |

Completion rule: `flagged` when the flag is accepted; `assessed` when the
submission is graded at or above the lab's threshold. A course can require
`assessed` rather than `flagged`.

## UI

- Lab page: "Evidence notebook" panel appears when the lab requires it.
- Sections render from `evidence_required`; timeline and findings are small
  editable tables, not free text.
- The flag field stays, labelled "solvability check".
- Instructor view: queue, rubric rows from `assessment_criteria`, score,
  feedback. Reuse the existing reauth and audit patterns.

## Rollout

1. Migration and model, with `assessment_mode` off by default.
2. API + tests (tenant isolation, required-field validation, regrade audit).
3. UI for the three pilot labs: `malware-1-7-embedded-js-worddoc-inetsim`,
   `forensics-1-1-windows-memory-volatility`, `malware-1-6-email-attachment-analysis`.
4. Extend `audit-privacy-exclusions`-style gates: a lab marked
   `analyst_finding_required` must define at least one rubric row.

## Decisions (2026-11-28)
- **UI scope:** learner panel plus instructor queue and grading. Exports,
  analytics, and rubric templates are later.
- **Lab networks:** the platform enforces the declared path. Labs declare
  networks and edges; the launcher attaches only the declared networks, so the
  attacker cannot reach an inner tier the story says is segmented.
- **Exam mode:** midterms, finals, and capstones hide hints, log reveals, and
  require the report: Nexus, Apex, Atlas, Pinecrest, Kestrel, Zenith, Titan.
- **i18n:** the first UI is English-only. The untranslated-string baseline grew
  by ~104 strings; translating the notebook is a follow-up.

## Grading scope and the remaining tenancy gap

`Lab` has no `institution_id`, so `require_tenant` cannot scope a submission to
the lab's owner. The learner endpoints are safe because every row is scoped to
`user.id` and the lab must be visible to that learner.

The instructor queue and grading endpoints close most of that gap through the
course instead. A platform `admin` may grade any submission. An
`institution_admin` may grade a lab assigned to a course in their own
institution. An instructor may grade a lab only when it is assigned to a course
they own (`CourseLabAssignment` joined to `Course.instructor_id`). Every other
caller gets a 403 on both the queue and the grade call, so the queue is never a
filtered page that leaks counts. Each grade and regrade is written to the audit
log with the actor, learner, lab, score, and previous score.

Two gaps remain. The table still has no tenant column of its own, so it is not
in `tenant_rls.TENANT_TABLES` and database-level RLS does not cover it. Course
co-instructors and teaching assistants (`course_staff`) are not recognised yet;
only `courses.instructor_id` is.

## Exam mode

Labs used as midterms or capstones set `assessment_mode: exam`:

- hints stay hidden; the "reveal" action is unavailable, or records a
  `guided` flag when an instructor enables it for accessibility;
- hint reveals are logged and visible to the grader, so a four-hint attempt is
  distinguishable from an unaided one;
- the report is required; the flag alone never completes the attempt.

This separates practice from assessment without removing the accessibility path
for a learner who is genuinely stuck.

## Why this comes before more lab edits

Fifteen reviews found the same gap. Rewriting labs without the submission object
just moves the shortcut one step; the object makes the reasoning the grade, and
the lab edits then become small, purposeful additions.
