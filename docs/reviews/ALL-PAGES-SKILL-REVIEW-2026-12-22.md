# All-pages skill review and recommendations — 22 December 2026

Status: **review completed; recommendations recorded, not implemented.** This
page is the persistent record so the next documentation/UI pass does not have to
rediscover the same findings. Verify counts and file paths against the current
tree before acting; the signed tag and `versions.yaml` win.

## Scope and skills applied

Reviewed every route-level Vue view and shared shell/component that frames a
page, plus the learner workspace, admin, instructor, auth, public, and
certificate surfaces. Applied the project skills: `opencyberrange-design`,
`opencyberrange-design-tester`, `opencyberrange-student-tester`,
`opencyberrange-inclusive-curriculum`, `opencyberrange-course-content-management`,
`opencyberrange-dean`, `opencyberrange-learning-impact`,
`opencyberrange-education-data-analyst`, `opencyberrange-program-management`,
`opencyberrange-software-security`, `opencyberrange-ha-architecture`,
`education-support-technologist`, `ecosystem-tooling-and-reporting`,
`documentation`, and the UI advisory skills where they do not conflict with the
project design system. `code-improvement` was applied to the modularity and
test-coverage findings.

Automated evidence: `npm run lint` (0 errors), `npm run check:a11y` (571
findings across 73 files), `npm run check:i18n` (6003 bare strings across 141
files), `npm run check:bundle`, `scripts/audit-ui-affordances.py` (491 findings:
35 high, 456 low), `check-onboarding.py`, `check-beginner-help.py`,
`check-inclusive-language.py`, `audit-professional-language.py`,
`audit-publication.py`, `check-links.py --mkdocs`, and the focused backend /
frontend test suites used for the 5.65.77 release. Screenshots were refreshed
against development on 22 December with synthetic demo accounts and Privacy Mode
on; see [Manual screenshots](../MANUAL-SCREENSHOTS.md).

## Highest-priority recommendations

### P0 — correctness, privacy, and accessibility

1. **Remove the peer-visible legacy course scoreboard and self-rank** —
   `platform/frontend/src/views/Course.vue` still contains dead
   `activeTab === 'scoreboard'` markup that fetches
   `GET /api/courses/{id}/scoreboard`; the endpoint returns peer usernames,
   student IDs, scores, and achievements to any enrolled student. The student
   dashboard also displays `scoreboard_rank` computed without the course-valid
   enrolment/reset helper. This conflicts with the course-content-management
   no-scoreboard rule and the learning-impact/dean no-public-ranking stance.
   Restrict or retire the endpoint and remove the rank from the learner
   dashboard (or recompute with the same course-valid helper if a private
   self-position is explicitly approved).
2. **Fix the broken route/link paths found in the shell**:
   - `CommandPalette.vue` links **Evidence notebook** to `/evidence`; the route is
     `/my-evidence` (the catch-all silently redirects to `/dashboard`).
   - `InstructorPanel.vue` pushes `/studio`, but no frontend `/studio` route
     exists; the exercise-authoring button appears only when the optional module
     is present. Add the route/view or remove the button and profile claim.
3. **Finish the destructive-confirmation migration** — 57 native confirm sites
   (`window.confirm`/bare `confirm()`) and 8 `window.prompt` sites remain
   (`Admin.vue`, `InstructorPanel.vue`, `Course.vue`, `Competitions.vue`,
   `CoursePlanningPanel`, `IdentityProvidersPanel`, `LtiPlatformsPanel`,
   `OpenBadgesPanel`, `SecurityCenter`, `TrackDetail.vue`). Use one
   `useConfirm()`/`ConfirmDialog` pattern with the object named and danger
   styling; prompts need labelled inputs and validation.
4. **Fix keyboard access on clickable non-controls** — `WorkbooksLanding.vue`
   opens workbook cards from a `<div>`/click only; `InstructorDashboard.vue`
   clickable `<h2>`; `InstructorPanel.vue` invite code/removable course pills;
   `Course.vue` clickable scoreboard row; `ChangePassword.vue` icon-only
   password toggles lack accessible names. Convert to native buttons/links or
   add complete role/tabindex/key handling.
5. **Close modal focus gaps** — `CommandPalette.vue` (no focus trap or focus
   restore), `GuidedTour.vue` (no focus move/trap, global Enter handler can
   activate while focus is on another control), `ReauthDialog.vue` and
   `PulseSurveyModal.vue` (no Escape/trap), and `ConfirmDialog.vue` (initial
   focus but no Tab trap/restore). Reuse the existing `v-modal-dialog` directive
   or one shared dialog primitive instead of adding another framework.

### P1 — learner clarity and content truth

6. **Fix misleading Discovery copy** — `Discover.vue` says instructors see
   aggregates, not individual growth; instructors and course staff can see
   course progress/evidence for assigned learners. It also calls the three
   suggested labs "short" while advertising 120-minute exercises, and hardcodes
   lab slugs/titles that can drift from the catalogue. Use truthful privacy copy,
   realistic duration wording, and catalogue-backed validation.
7. **Remove the age-coded achievement language** (already corrected in 5.65.77
   for the visible label/description; internal constant `HIGH_SCHOOL_EXPLORER`
   remains for compatibility — do not expose it).
8. **Reconcile counts and claims across active docs**: 224 lab definitions, 213
   workbook links, 176 public, 47 course-scoped, 14 tracks; 164 certification
   questions across 9 pathways; 26 lab/track quiz banks with 158 questions. The
   manual and onboarding docs were refreshed on 22 December; historical archive
   pages keep their snapshots labelled as historical.
9. **Fix the learner-visible validity gaps** — `Impact.vue` says points are
   shown only after verification but renders provisional points on unverified
   contributions. Resolve the copy or the display rule. Align the manual/FAQ
   and any onboarding docs whenever the rule changes.

### P2 — design system, maintainability, and guardrails

10. **Token pass** — hardcoded hex colours remain across many surfaces
    (`RangeBox.vue` ~52, `TrackDetail.vue` 45, `Profile.vue` 28, `Admin.vue`
    79 occurrences, `InstructorPanel.vue` 74, `Login.vue` 57, `Register.vue`
    26). Prioritize RangeBox viewer chrome so dark/light/high-contrast actually
    reaches it, then high-traffic auth/profile/admin surfaces. Keep track colour
    from the API as the documented exception.
11. **Continue monolith extraction** — `Admin.vue` (~418 KB), `InstructorPanel.vue`
    (~199 KB), `TrackDetail.vue` (~178 KB) are still single-chunk downloads and
    hold unrelated state/parsers. Extract panels while touching each area;
    `AdminSystemTab` is the model. Add a route-chunk budget only after a
    measured baseline so splits have a guardrail.
12. **Session-state consistency** — role/session parsing is duplicated in the
    router, `App.vue`, components, and composables. Consolidate into one
    `useSession()` composable; make the setup-check guard retry transient
    failures rather than sticky for the session.
13. **Error taxonomy** — hand-written error copy is scattered. Build a small
    `apiErrors.js` map keyed by stable `X-Error-Code`/status so technical
    failures are never presented as learner mistakes across RangeBox, quizzes,
    submissions, and admin.
14. **Reduce a11y/i18n baselines over time** — the gates only prevent growth.
    Top a11y files: `Admin.vue` (113), `InstructorPanel.vue` (53),
    `IdentityProvidersPanel.vue` (43), `Profile.vue` (37), `SecurityCenter.vue`
    (33). Migrate strings on touch and lower baselines; do not raise them without
    a recorded review.
15. **Tooling/CI** — keep Playwright/axe smoke scripts as the learner-journey
    gate; add explicit `vue/no-v-html` lint protections with reviewed exceptions
    (existing v-html sites already document DOMPurify); add a dependency-override
    review to the dependency-currency check and revisit `glob`/`minimatch`
    overrides.

## Page-cluster notes

| Cluster | What holds up | Watch next |
|---|---|---|
| Dashboard, Discover, Profile, Impact, Journey, Career Atlas | Strong evidence-first copy, no unsupported precision in profile/atlas, improved external-credential panel and manual | Discover privacy/duration copy; Impact provisional points; keep external-credential scoring bounded |
| Exercises, TrackDetail, RangeBox, ExerciseQuiz, Practice, LabSubmission | Existing split workspace, progressive hints, quiz feedback, evidence notebook, server scoring | Extract workspace shell per MVP; standalone RangeBox extend guard; RangeBox token pass; keyboard paths |
| Courses, CourseList, InstructorPanel, InstructorDashboard, EvidenceReview, SubmissionQueue, Reports, Surveys | Clear instructor scoping and cohort suppression copy | Native confirms/prompts; clickable h2/row/pills; scoreboard dead code; monolith extraction |
| Admin and settings panels | Admin attention landing, disk management reachability, system/security split, achievements/question banks | 113 a11y findings; inline styles/hex; several native confirm/prompt actions; keep panels extracted |
| Auth, Setup, Privacy, PublicAbout, VerifyCertificate, BadgeViewer | Focused public flows, public verification has explicit states and low PII | ChangePassword accessible names; keep screenshots masked; ensure public copy stays in sync |
| Events, Celebrations, Competitions, Community events | Good opt-in/celebrity-wall boundaries and event state copy | Native confirm on delete; keep leaderboard opt-in and minors excluded |
| Workbooks, Workbook answers, Wiki | Clear origin/cookie model and versioned answers | Workbook card keyboard path; Admin workbook management discoverability; keep screenshots current |

## Documentation and onboarding follow-through

Refreshed on 22 December 2026 (verify the current tree and documentation
register for live counts):

- `Manual-Lite/` core, student, instructor, admin, professional, and enterprise
  pages brought to Release 5.65.77; added
  `02_Student_Guide/35_External_Credentials.md`, updated disk/NICE/admin tab and
  privacy copy, and refreshed the screenshot set with synthetic demo accounts
  and Privacy Mode on.
- `.onboarding-docs/` updated for PostgreSQL 17, current routes/views, external
  credentials, quiz coverage, NICE/disk/log operations, release checks, and
  links to this plan/backlog.
- Active docs counts/privacy cleanup and `documentation-map` regeneration are in
  the same change set.

Remaining for the next documentation pass is tracked in
[Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md). The workspace
implementation plan is in [Student Lab Workspace MVP](../STUDENT-LAB-WORKSPACE-MVP.md).
