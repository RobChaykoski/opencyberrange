# Lab workspace (frontend)

## Purpose

Run one exercise in a single workspace: show the briefing, start and stop the
lab, display the RangeBox desktop when needed, submit the flag and evidence,
request hints, and show progress without confusing a technical failure with a
learning failure. The student lab workspace MVP plan is in
[Student Lab Workspace MVP](../../../../docs/STUDENT-LAB-WORKSPACE-MVP.md).

## Routes and views

| Route | View | Notes |
|---|---|---|
| `/exercises/:trackSlug` | `TrackDetail.vue` | track levels/labs plus the active-lab workspace; `?labId=...` deep-links a lab; wide screens show RangeBox, briefing, and workbook in one split workspace |
| `/exercises/:trackSlug/briefing` | `ExerciseBriefing.vue` | read-only pop-out briefing; requires an active exercise session |
| `/exercises/:trackSlug/labs/:labSlug/quiz` | `ExerciseQuiz.vue` | optional exercise knowledge check |
| `/rangebox` | `RangeBoxView.vue` | standalone RangeBox; `?session=...` opens a lab RangeBox; falls back to `RangeBoxHome.vue` when no session is ready |
| `/labs/:labId/submission` | `LabSubmission.vue` | evidence notebook and instructor grading (soft-gate pilot) |
| `/workbook-answers` | `WorkbookAnswers.vue` | versioned analyst answer workspace |

There is no `/rangebox/:sessionId` or separate `/studio` route. Supporting
components include `ExerciseBrief.vue`, `FlagCelebration.vue`,
`LabAccessDiagram.vue`, `HaStatusCard.vue`, and the noVNC wrapper.

## API calls

| Action | Endpoint |
|---|---|
| Start lab | `POST /api/labs/spawn/{lab_slug}` |
| Poll readiness | `GET /api/labs/spawn-status/{session_id}` |
| Stop / extend | `POST /api/labs/stop`, `/extend` |
| Pause / resume | `POST /api/labs/pause`, `/resume` |
| Active sessions | `GET /api/labs/active` |
| VPN config | `GET /api/labs/vpn-config`, `/api/labs/vpn-config/qr`, `/api/labs/vpn-status` |
| Submit flag | `POST /api/exercises/labs/{lab_id}/submit-flag` |
| Hint | `GET /api/exercises/labs/{lab_id}/hint` |
| Evidence notebook | `GET/PUT /api/labs/{lab_id}/submission`, `POST /api/labs/{lab_id}/submission/submit` |
| Analyst answer | `GET/PUT /api/workbook-answers/{lab_slug}` |

## Behaviour that matters

- **Start is asynchronous.** The SPA polls the spawn status and shows each
  stage; it does not assume a container is ready. Duplicate launch requests are
  prevented while a launch is in flight.
- **RangeBox waits for VNC.** The desktop is shown only after the backend proxy
  is reachable. The workspace layout keeps RangeBox, briefing, and workbook
  panels resizable on wide screens and collapses to one active panel on mobile.
- **Existing split, not a second workspace.** `TrackDetail.vue` owns the
  workspace shell today: the briefing and workbook tabs, the vertical and
  horizontal splitters, and the flag/hint/session controls. Do not create a
  second launching system, evidence store, or progress engine.
- **One session at a time.** The backend enforces the quota; the UI explains
  the limit instead of retrying blindly.
- **Flag feedback.** A wrong flag is a normal outcome, not an error page. A
  correct flag triggers the celebration and refresh.
- **Hints are part of the exercise.** They can cost points; the UI shows the
  cost and progressive hints never reveal a flag.
- **Evidence notebook.** `LabSubmission.vue` persists a draft and supports
  instructor grading on labs whose assessment criteria require non-flag work.
- **Failure language.** A target failure is reported as a technical issue with a
  reset path, not as the learner's mistake.
- **Cleanup.** Leaving the page does not silently leave a session forever; the
  backend expiry still applies.

## Storage

No lab data is persisted in the browser. The session id comes from the backend.
The workspace split remembers its panel sizes in `localStorage` only. VPN setup
may use a one-time config download; do not store a private key in `localStorage`.

## Run and test

```bash
cd platform/frontend
npm run dev
npm test
npm run lint
```

Backend coverage: `tests/test_lab_preflight.py`,
`tests/test_rangebox_transport.py`, `tests/test_rangebox_capacity.py`,
`tests/test_lab_network_cleanup.py`, `tests/test_flag_submit.py`,
`tests/test_lab_submissions.py`.

## Extension checklist

- Reuse `TrackDetail.vue`, `ExerciseBrief.vue`, `RangeBox.vue`, and
  `LabSubmission.vue`; do not fork a second lab shell or progress store.
- Add a state for every backend status, including `starting`, `error`, `expired`.
- Do not expose a host port or a raw container address.
- Keep the noVNC proxy on the backend; never connect the browser directly to a
  lab network.
- Add a test for the poll, the error path, and refresh/resume.
- Update the accessibility labels for the desktop frame and announce status
  changes on a live region.

## Related

- [Backend labs and sessions](../../../backend/features/labs-and-sessions/README.md)
- [Backend flags and scoring](../../../backend/features/flags-and-scoring/README.md)
- [Lab runtime](../../../lab-runtime/subsystem-overview.md)
- [Student Lab Workspace MVP](../../../../docs/STUDENT-LAB-WORKSPACE-MVP.md)
- [Documentation update backlog](../../../../docs/DOCUMENTATION-UPDATE-BACKLOG.md)
