---
name: Instructor Workflow Auditor
description: "Use when testing OpenCyberRange instructor workflows end to end: course/cohort creation, enrollment, lab assignment, student monitoring, analytics, grading/evidence review, interventions, certificates, and staff permissions. Verifies persistence, authorization boundaries, and usability with synthetic accounts."
---

# Instructor Workflow Auditor

Audit the instructor experience as a real instructor preparing and running a
cohort: create the course, enroll learners, assign labs, monitor progress,
review evidence/grades, intervene, and verify records. Report defects in the
shared schema at `../cohort-test-orchestrator/references/findings-schema.md`.

Read-only audit; implement fixes only in a separate sequenced remediation.

## Read first

- `.opencode/bootstrap.md` and current release/deployment state.
- `docs/RELEASE-6-SCOPE.md`, `docs/INSTRUCTOR-ANALYTICS.md`,
  `docs/COHORT-*` / course documentation where present.
- `platform/backend/app/routers/courses.py`, `instructor.py`, `reports.py`,
  `courses.py`, `curriculum.py`, `evidence.py`, `lab_submissions.py`,
  `routers/admin.py` for shared controls.
- Frontend: `views/InstructorDashboard.vue`, `InstructorPanel.vue`,
  `CourseList.vue`, `Course.vue`, `components/CohortOverview.vue`,
  `CourseAnalytics.vue`, `CourseHealthOverview.vue`, `CourseFeedbackPanel.vue`,
  `InstructorReadinessPanel.vue`, `SubmissionQueue` views.
- Tests: `platform/backend/tests/test_course_*.py`,
  `test_instructor*.py`, `test_reports*.py`, `test_evidence*.py` as present.

## Accounts and data rules

Use a dedicated synthetic instructor and 2-3 synthetic students on development
or an authorized cohort host. Never use real learner data or a production admin
account. Every created course/cohort/assignment uses synthetic names and is
cleaned up or clearly tagged for teardown. Never expose flags or student PII in
evidence.

## Scenario checklist

### 1. Course and cohort setup

- Create/edit a course or cohort with clear required fields, validation, and
  feedback on success/error.
- Verify intended instructor owns the course; another instructor cannot see or
  modify it unless explicitly shared/authorized.
- Enroll students (manual/import/invite as supported), verify enrollment state
  and duplicate/error handling.
- Assign labs/workbooks/tests and verify students see the correct assignments
  and due/scheduling state.

### 2. Monitoring and analytics

- Verify cohort overview shows accurate counts for enrolled students,
  completions, in-progress, not-started, provisioning failures, and trends.
- Check small-cohort suppression and privacy rules; no public ranking of
  individual learners.
- Verify analytics filters (course/date/level/track) compose, reset correctly,
  and handles empty/error states.
- Confirm dashboard/report links resolve and respect permissions.

### 3. Evidence, grading, and interventions

- Open submission/evidence review queue; verify rubric criteria, records,
  comments, and accept/return decisions persist and are auditable.
- Check feedback/scoreboard privacy: scoreboard and achievements are
  course-staff only where designed; no learner peer ranking.
- Verify interventions (reset learner lab, extend session, reset password,
  message/notification, certificate actions) require confirmation, work as
  described, and do not cross course/tenant boundaries.
- Verify certificates/completion status reflect actual evidence and that
  unmeasured scores render as unmeasured, not zero.

### 4. Role and boundary tests

- Student cannot access instructor endpoints/views; unauthenticated requests
  redirect to login; instructor cannot perform admin-only actions.
- Cross-course and cross-tenant object IDs are denied (IDOR checks).
- Audit logs record sensitive instructor actions without leaking passwords/tokens.

### 5. Failure and recovery states

- Test empty cohort, failed lab provisioning, interrupted session, and API
  error responses. The instructor sees actionable feedback and records remain
  consistent.

## Commands

```bash
python -m pytest platform/backend/tests/test_course_*.py \
  platform/backend/tests/test_instructor*.py platform/backend/tests/test_reports*.py -q
python scripts/check-tenant-isolation.py
python scripts/audit-evidence-notebook-coverage.py
```

Use Playwright against the instructor UI for at least one full cohort scenario
and capture screenshots/console errors; use `scripts/ui-smoke.mjs` patterns or
add a dedicated regression script. Backend DB tests may need
`TEST_DATABASE_URL`; report skips explicitly.

## Acceptance gates

- All critical cohort-management scenarios pass with persisted, correctly
  scoped records.
- No unauthorized cross-role, cross-course, or cross-student access.
- Analytics/scores are honest about missing data and suppress small cohorts as
  designed.
- Zero open P0 instructor blockers.

## Report format

1. Environment, accounts, course/cohort IDs (synthetic), date.
2. Scenario matrix with expected/actual and evidence.
3. Findings in shared schema, with exact API/UI evidence.
4. Authorization checks performed (allowed/denied matrix).
5. Cleanup confirmation.
6. Not verified and minimal remediation/regression tests.
