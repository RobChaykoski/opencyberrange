# Student Lab Workspace MVP

Status: **proposed, not implemented.** This page is the tracked plan for the
Student Lab Workspace recommendations. It adapts the product brief to the
current repository: Vue 3 + Vite, the existing RangeBox/noVNC client, and the
existing lab, flag, hint, evidence, and progress APIs. It does not authorize a
second lab-launching system, evidence store, or progress engine.

## MVP objective

One lab. One workspace. One continuous learning experience.

A learner must be able to open an available or assigned exercise, understand its
objectives, launch a browser-based RangeBox, work through tasks without leaving
the workspace, request existing hints, submit a flag or evidence, receive
validation feedback, save notes, refresh and resume, and complete the lab while
the existing achievements, reporting, and competency records continue to work.

The design principle is **grade-school simple, PhD capable**: a beginner sees the
next action and one primary control; an advanced learner can open the deeper
evidence, tools, and investigation views without turning the page into a
dashboard.

## Existing components to reuse

The audit found the workspace foundation is already in `TrackDetail.vue`. The
MVP must extend and split that shell, not create a parallel exercise page.

| Capability | Existing owner | Reuse / change |
|---|---|---|
| Active-lab workspace and controls | `platform/frontend/src/views/TrackDetail.vue` | Extract the workspace shell; keep `/exercises/:trackSlug?labId=...` deep links |
| Briefing and workbook | `ExerciseBrief.vue`, `ExerciseBriefing.vue`, workbook iframe | Reuse read-only briefing and existing workbook pane |
| RangeBox and noVNC | `RangeBox.vue`, `RangeBoxView.vue`, `RangeBoxHome.vue`, backend `routers/rangebox.py` | Keep the existing VNC proxy, session ticket, and launch APIs |
| Session lifecycle | `routers/labs.py`, `services/docker_manager.py`, `lab_preflight.py`, `rangebox_capacity.py` | Use backend status as authoritative; no new orchestrator |
| Flags, hints, progress | Existing `/api/exercises/labs/{id}/submit-flag`, hint, progress, and completion services | Keep existing validation and achievement hooks |
| Evidence notebook | `LabSubmission.vue`, `routers/lab_submissions.py`, `lab_submissions` table | Surface as the workspace evidence drawer; keep draft/save/grade semantics |
| Analyst answers | `WorkbookAnswers.vue`, `routers/workbook_answers.py` | Link from the workspace; do not duplicate storage |
| Optional quiz | `ExerciseQuiz.vue`, `services/exercise_quiz.py` | Link from the mission panel after the lab, not as a gate |
| Layout state | `TrackDetail.vue` vertical/horizontal splitters and `localStorage` split keys | Reuse keyboard-operable separators and persisted sizes |

Known pre-work from the frontend review: the standalone RangeBox extend action
must not post to `/labs/extend` when no lab session exists, and RangeBox chrome
still needs a token/theme pass (including high-contrast). These are tracked in
the [documentation update backlog](DOCUMENTATION-UPDATE-BACKLOG.md) and should
ship before or with the workspace shell.

## Layout

The workspace is a single route with three regions plus a compact header:

- **Mission panel** (default 25–30%): objectives, prerequisites, task list,
  current task, progressive hints, answer/flag submission, validation feedback.
  Collapsible, independently scrollable, resizable.
- **Work area**: existing RangeBox/desktop, session status, launch/reconnect/
  fullscreen controls, and supported lab tools. It keeps the largest share of
  space and can be expanded to fullscreen.
- **Evidence drawer** (not a permanent third column): notes, saved draft, linked
  lab-submission notebook and answer state. Collapsible and persistent. Keep the
  existing evidence notebook as the record of truth; add lightweight task notes
  only where the existing submission API cannot express them.
- **Workspace header**: lab status, elapsed/session time, current task progress,
  exit/save controls. The global app sidebar collapses while a lab is open and
  returns on exit.
- **Contextual footer**: show validate, submit, save, reconnect, or continue only
  when that action is relevant.

The existing `TrackDetail.vue` split already provides RangeBox, briefing, and
workbook on wide screens and tabs on narrow screens. The MVP adds explicit
**Guided**, **Focus**, **Investigation**, and **Advanced** presets on top of that
shell and remembers the selected layout with the panel sizes.

## Lab lifecycle and interface states

Every lab uses the same lifecycle: **Prepare → Launch → Orient → Work → Validate
→ Reflect → Complete**. Each state comes from the backend, not a frontend guess.

| State | Learner sees | Available action |
|---|---|---|
| Not started | Objectives, prerequisites, duration, tools | Launch |
| Provisioning | Visible progress; no duplicate launch | Wait; cancel if supported |
| Ready / Running | Active session, tasks, desktop and evidence controls | Work, request hint, save, submit |
| Disconnected | Browser connection interrupted; environment state shown separately | Reconnect |
| Expired / Stopped | Environment is gone, with reason | Restart or return to the lab list |
| Failed | Specific technical reason and next path | Retry or ask for help |
| Completed | Completion summary and recorded progress | Review or continue |

Separate **environment state** (provisioning, running, stopped, failed) from
**browser connection state** (connected, reconnecting, disconnected). A refresh or
temporary network loss must not claim a live lab is stopped and must not discard
persisted notes or submissions.

## Task and feedback model

Replace the long static instruction block with ordered tasks. Each task carries
an objective, relevant background, required tool, expected outcome, optional
hints, evidence requirement, validation result, and completion state. A task
completes from existing flag/evidence validation. Do not reveal an answer on
hint request; keep progressive hints and record hint use through existing
mechanisms.

Feedback vocabulary is fixed and distinct from competency judgement:

- **Correct** — the submitted result satisfies the requirement.
- **Incomplete** — a required evidence item or explanation is missing.
- **Incorrect** — the result does not satisfy the validation criteria.
- **Unable to verify** — the platform or service could not complete the check.
- **Needs review** — an instructor must evaluate the submission.

A technical failure is never shown as an incorrect learner answer or a
competency failure. Incorrect submissions never erase prior work.

## Persistence, recovery, and evidence

- **Notes and tasks** survive refresh and sign-out. Use the existing
  `lab_submissions`/`workbook_answers` storage where it fits; if a task-level
  note needs a small extension, add an authenticated migration and test rather
  than a second evidence system. Sanitise and render notes as text/Markdown with
  the existing DOMPurify path.
- **Resume** restores the last lab and task context. If the backend session still
  exists, reconnect to the same RangeBox. If it expired, explain that clearly and
  offer restarting without silently resetting academic progress.
- **Validation** stays authoritative on the server. Completion, achievements,
  certificates, competency evidence, and reporting keep using the existing
  services.
- **Evidence** reuses `LabSubmission.vue` and the existing notebook/grading
  workflow; optional notes are not graded unless the lab explicitly requires
  them. Advanced provenance/hashes and multi-artifact evidence remain later work.

## Accessibility and responsive behaviour

Target **WCAG 2.2 AA**:

- Full keyboard operation, logical focus order when panels open/close, and
  visible focus. Reuse the existing keyboard-operable splitters and directly
  address the CommandPalette/GuidedTour/ReauthDialog/PulseSurveyModal gaps in the
  backlog.
- Screen-reader announcements for lab status and validation changes, without
  announcing every poll tick.
- Adjustable text size, existing dark/light/high-contrast themes, reduced-motion
  support, and alternatives to drag-and-drop (presets and resize buttons).
- On mobile, one active panel with a clear switcher/tab bar rather than shrinking
  three panels; keep the existing desktop-recommended notice for RangeBox.
- Accessible validation messages with field association and a safe default.

## Recommended implementation sequence

### Stage 1 — workspace foundation (P0)

Extract the active-lab workspace shell from `TrackDetail.vue`; add the mission
panel structure, task navigation, header lifecycle state, RangeBox integration,
and contextual footer. Keep the existing route/deep links and backend APIs. Exit:
a learner can open an existing lab and operate RangeBox inside the unified shell.

### Stage 2 — learning workflow (P0/P1)

Add structured tasks backed by existing exercise metadata, progressive hints,
flag/evidence submission, validation states, persistent task progress, and the
evidence drawer reusing `LabSubmission.vue`. Exit: a learner can complete an
exercise without leaving the workspace, and refresh restores task context.

### Stage 3 — continuity and quality (P1)

Add session recovery, explicit reconnect/expired states, task notes persistence
(using existing storage or a small authenticated extension), layout presets,
accessibility fixes, and Playwright/axe smoke coverage for the complete learner
journey. Exit: refresh/resume preserves persisted work; critical a11y blockers
are zero.

### Deferred until after MVP

AI tutoring, full evidence-chain management, Cyber DNA/GPS visualizations inside
the lab, multiple concurrent RangeBoxes, collaborative workspaces, advanced
timelines, new scoring models, complex custom layouts, and historical analytics.
Cyber DNA and Career GPS receive the existing evidence updates quietly; no new
precision or scores are invented for the workspace.

## Tool decisions

Use the existing stack first. **Do not install React-only libraries**
(`react-resizable-panels`, Radix UI, TanStack Query, XState) in this Vue 3
application. They do not fit the component model and would create a parallel
frontend stack.

| Need | Decision |
|---|---|
| Resizable/collapsible panels | Reuse the existing Vue/CSS splitter in `TrackDetail.vue`; formalize it as a shared workspace component |
| Accessible dialogs/menus/tooltips | Reuse existing components and the `v-modal-dialog` directive; fix the remaining focus gaps rather than adding Radix |
| Server state/caching | Existing Axios client and Vue composables; do not add TanStack Query |
| Lifecycle state machine | Start with an explicit Vue composable/reducer for lab + connection states; add XState only if the transition table proves too complex |
| Notes/editor | Plain textarea/Markdown with DOMPurify first; evaluate CodeMirror 6 only if editing complexity requires it |
| Terminal | Use existing RangeBox/noVNC first; evaluate xterm.js only when an authorized terminal service exists |
| Remote desktop | Keep existing noVNC/RangeBox; evaluate Guacamole only if another protocol is genuinely required |
| Charts | Existing ECharts 6 |
| End-to-end and a11y testing | Existing Playwright scripts (`scripts/ui-smoke.mjs`, `ui-tools-map-smoke.mjs`, `ui-manual-screenshots.mjs`) and axe-core; promote the learner journey to a stable CI gate with pinned dev dependencies before declaring MVP done |

## Security and privacy rules

- Enforce authorization and ownership on every lab/session/note operation on the
  server; the workspace is not a security boundary.
- Never expose infrastructure credentials, host ports, raw container addresses,
  flags, VPN keys, or learner PII in UI copy, screenshots, logs, or URL queries.
- Sanitise student-authored notes; never render untrusted HTML.
- Destructive stop/reset/disconnect actions require confirmation naming the
  object and consequence; do not use native `window.confirm` for new actions.
- Preserve lab isolation and existing session ticket/VNC proxy behaviour.

## Acceptance targets for a small pilot

Validate these with 5–10 beginners and experienced learners before wider rollout;
they are targets, not measured claims.

| Scenario | Target |
|---|---:|
| Beginner identifies the first task | Within 30 seconds |
| Launch a browser-compatible lab | One primary action |
| Switch between instructions and RangeBox | One interaction |
| Save a finding | Two interactions or fewer |
| Resume after browser refresh | Same lab and task context restored |
| Recover from temporary connection loss | No loss of persisted learner work |
| Submit an answer | Clear result and actionable feedback |
| Complete a lab | Evidence and competency records update consistently |
| Pilot launches succeed | ≥95% |
| Resume success for active sessions | ≥95% |
| Lost persisted progress during refresh | 0 incidents |
| Critical accessibility blockers | 0 |
| Existing validation regressions | 0 |

## First representative labs

Pilot the MVP on one lab that exercises the full workflow (launch, instructions,
hints, flag, evidence, completion), then a second lab with different technical
requirements (network analysis or digital forensics) before changing the default
experience across the catalogue.

## Related

- [All-pages skill review and recommendations](reviews/ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Documentation update backlog](DOCUMENTATION-UPDATE-BACKLOG.md)
- [Profile experience review](PROFILE-EXPERIENCE-REVIEW.md)
- [Manual screenshots](MANUAL-SCREENSHOTS.md)
- [Frontend conventions](../.onboarding-docs/frontend/subsystem-overview.md)
