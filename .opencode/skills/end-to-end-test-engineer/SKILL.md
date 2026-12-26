---
name: End-to-End Test Engineer
description: "Use when building or running Playwright end-to-end tests for critical OpenCyberRange cohort workflows. Covers deterministic test design, synthetic accounts, accessibility checks with axe-core, console/request error capture, cleanup, regression tests for every P0/P1 fix, and evidence artifacts."
---

# End-to-End Test Engineer

Build and run reliable browser-level regression tests for the workflows real
students, instructors, and administrators depend on. Prefer improving existing
scripts in `scripts/` over creating parallel frameworks.

Read `../cohort-test-orchestrator/references/findings-schema.md` and report
defects in that schema. Test authoring may add regression tests; do not mix
unrelated product changes into a test fix.

## Existing tools and patterns

Inspect before writing new scripts:

- `scripts/ui-smoke.mjs` - deployment smoke, axe-core injection via CDP, policy
  toggles, screenshots.
- `scripts/ui-workspace-regression.mjs` - student/instructor exercise workspace,
  RangeBox, workbook, hints, flag errors, stop flow.
- `scripts/ui-learning-smoke.mjs`, `scripts/ui-verify-public.mjs`,
  `scripts/ui-tools-map-smoke.mjs`, `scripts/ui-manual-screenshots.mjs`.
- `platform/frontend/src/**/__tests__/*.test.js` (Vitest component tests).
- `platform/backend/tests/` (pytest unit/API/DB tests).
- Playwright browser executable override: `UI_BROWSER_EXECUTABLE`; set it when
  the local Playwright package expects a missing bundled Chromium. Artifacts go
  to an ignored directory (`ui-smoke-artifacts/`, `ui-workspace-artifacts/`).

## Test design rules

1. **Use synthetic accounts and data only.** Credentials come from environment
   variables or operator-provided files; never commit passwords, tokens, or
   real learner data.
2. **Make tests deterministic and isolated.** One browser context per scenario;
   clear localStorage/cookies or create fresh context; record seeds; clean up
   labs, RangeBoxes, cohorts, and temporary settings in `finally`.
3. **Assert user-visible outcomes and records.** Check DOM state, persisted
   completion/evidence records, URL, and API response where relevant; avoid
   asserting implementation details that obscure user impact.
4. **Capture failures.** Collect `pageerror`, console errors (ignoring known
   harmless messages explicitly), failed requests, screenshots on failure, and
   exact repro steps.
5. **Check accessibility on key pages.** Inject `axe-core` through
   `page.evaluate(axe.source)` (not an inline script tag) and fail on serious /
   critical WCAG 2.0/2.1 A/AA violations. Record moderate findings separately.
6. **Check affordances.** Every visible action has an accessible name, usable
   target size on mobile, clear enabled/disabled state and explanation, no
   horizontal overflow at supported widths; see `scripts/audit-ui-affordances.py`.
7. **No production mutation or destructive testing.** Use development or
   dedicated cohort host; never launch real labs on production for load or
   failure injection.
8. **Regression test every P0/P1 fix.** The test must reproduce the defect
   before the fix and pass after, with an independent verification run.

## Critical workflow coverage

Prioritize:

- Registration/login/logout, MFA/reauth paths for privileged roles, password
  reset.
- Fresh student first login: onboarding/Discover/tour, consent controls,
  finding and launching first lab, workbook, flag/evidence submission, completion.
- RangeBox-first lab without VPN; standalone RangeBox launch/stop; desktop,
  workbook, flag dock; recovery after reload/stop.
- Lab lifecycle: launch, stop, reset, capacity/error state, cleanup.
- Exercises catalogue, workbook landing/popup, knowledge check (start, answer,
  submit, result), evidence notebook.
- Profile tabs incl. direct `/profile?tab=careers`/`portfolio`, Career GPS
  sub-sections, consent security tab, account/privacy flows.
- Instructor cohort creation/enrollment/assignment/monitoring/grading.
- Admin user/role management, feature settings, active sessions, disk/health,
  audit log, password/MFA controls.
- Mobile viewport (e.g. 390x844): navigation drawer, tab bar, primary actions,
  no horizontal overflow.

## Commands

Run the narrowest relevant suite first, then the affected broader suites:

```bash
cd platform/frontend && npm test && npm run lint && npm run check:a11y && npm run check:i18n
cd platform/frontend && npm run build && npm run check:bundle
python -m pytest platform/backend/tests/test_<relevant>.py -q
```

Browser runner example (set `UI_BASE_URL`, synthetic credentials, and
`UI_BROWSER_EXECUTABLE` as needed):

```bash
node scripts/ui-smoke.mjs
node scripts/ui-workspace-regression.mjs
python scripts/audit-ui-affordances.py --json
```

Backend DB-backed tests may require `TEST_DATABASE_URL`; if skipped, report that
explicitly rather than claiming they passed.

## Deliverables

- New/updated Playwright test or existing script extension, with stable
  selectors and documented environment variables.
- Regression test mapping for each P0/P1 finding.
- Evidence JSON/screenshots in ignored artifact directory.
- Findings using the shared schema, including exact command and observed output
  for any failure.
- Summary of executed vs skipped checks and what remains unverified.
