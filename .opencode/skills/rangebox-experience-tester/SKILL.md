---
name: RangeBox Experience Tester
description: "Use when validating RangeBox browser-first desktop access for students, including standalone and lab-scoped sessions, no-VPN launch, VNC/websockify readiness, capacity/queue states, image availability, workbook/flag-dock integration, mobile gate, session recovery, isolation, and cleanup."
---

# RangeBox Experience Tester

Verify that RangeBox is genuinely browser-first and usable without VPN or local
installs. Combine real browser interaction with backend/container evidence; a
rendered page is not proof the desktop is usable.

Read `../cohort-test-orchestrator/references/findings-schema.md` and emit
findings in that schema. Read-only audit: do not modify code during the pass.

## Read and inspect first

- `.opencode/bootstrap.md` and current release/deployment state.
- `RangeBox/entrypoint.sh`, `RangeBox/Dockerfile` and image variant dirs
  (`UbuntuBox/`, `RemnuxBox/`), `platform/backend/app/services/docker_manager.py`
  (standalone/proxy/bridge methods), `platform/backend/app/routers/rangebox.py`.
- `platform/frontend/src/views/RangeBoxHome.vue`,
  `RangeBoxView.vue`, `components/RangeBox.vue`,
  `platform/frontend/src/views/TrackDetail.vue`.
- Existing tests: `tests/test_rangebox_*.py`, `scripts/ui-workspace-regression.mjs`,
  `docs/reviews/RANGEBOX-SERIES-REVIEW-2026-12-06.md`.
- Previous findings in
  `../cohort-test-orchestrator/references/known-findings.md`.

## Test environments and accounts

Use a synthetic student account on development or an authorized cohort host.
Never use real learner data or production admin credentials. Inspect capacity,
installed images, and Docker state before launching; record whether on-demand
image builds are enabled. Clean up every session you start.

## Student experience checks

### 1. Discoverability and launch

- From Dashboard, sidebar, and an exercise page, can a first-time learner find
  RangeBox and understand the difference between standalone practice and a lab
  session?
- Verify primary action labels, disabled states (image not installed, capacity
  unavailable), and explanations. No dead ends.
- Check keyboard reachability, focus visibility, and mobile layout/gate. On
  mobile, verify the desktop warning and "open anyway" path are clear.

### 2. Standalone RangeBox

- Launch each installed image (at least Kali; note uninstalled variants).
- Verify status moves from starting to running/ready within a reasonable
  timeout, capacity count updates, and the desktop viewer renders (canvas /
  noVNC connection, not just an empty frame).
- Verify terminal input, window manager interaction, and keyboard/clipboard
  basics; capture screenshot and browser console/errors.
- Stop via confirmation, then confirm container and per-user network are
  removed and capacity returns to baseline.

### 3. Lab-scoped RangeBox

- Launch a RangeBox-first lab from the exercise page without VPN; verify the
  RangeBox desktop, workbook, and flag dock appear together and the laptop
  target network is reachable from the desktop.
- Verify the RangeBox can reach lab targets but not the platform, other
  students' boxes, or the host gateway. Check lab bridge/network rules.
- Confirm submitting work and stopping the lab cleans up both lab and RangeBox
  resources. Reload/reconnect during startup and while running; confirm session
  recovery or a clear safe failure.

### 4. Capacity, queue, and failure states

- Inspect capacity response and verify full-capacity queue/countdown/retry
  messaging. Simulate where safe.
- Test invalid/uninstalled image selection and backend launch error surfacing.
- Verify status polling stops after leaving the page and no stale session is
  left behind.
- Diagnose timeouts with container logs and network tests: check
  `entrypoint.sh` firewall rules (`OCR_PROXY_CIDR`, loopback, port 6080) against
  the actual standalone/proxy subnet and backend attachment. A running container
  with `ready: false` and websockify connection timeouts is a P0/P1 finding,
  not "still loading".

## Commands and evidence

```bash
python -m pytest platform/backend/tests/test_rangebox_launch_wait.py \
  platform/backend/tests/test_rangebox_capacity.py \
  platform/backend/tests/test_rangebox_proxy_network.py \
  platform/backend/tests/test_rangebox_transport.py -q
UI_BASE_URL=https://<dev-host> UI_STUDENT_USERNAME=<synthetic> \
UI_STUDENT_PASSWORD=<secret> node scripts/ui-workspace-regression.mjs
```

Also use Playwright for standalone `/rangebox` and lab launch/stop flows, plus
`docker inspect`/`docker logs` on the test container. Record container status,
`ready`, IP/subnet, firewall rules, and cleanup state. Never include tokens or
real credentials in artifacts.

## Acceptance gates

- All designated RangeBox-first labs launch and reach a usable desktop without
  VPN or local installs.
- Standalone and lab-scoped stop/reset clean up containers, networks, and viewer
  state.
- No cross-student or management-network reachability from inside RangeBox.
- Capacity/queue/unavailable states are clear, recoverable, and never stuck
  without feedback.
- Zero open P0 RangeBox blockers before cohort.

## Report format

1. Environment, commit/release, account, images available, capacity.
2. Scenario matrix: flow, expected, observed, timing, cleanup, verdict.
3. Findings in the shared schema; include exact error/log/network evidence for
   startup or readiness failures.
4. UX friction notes (labels, warnings, mobile, recovery).
5. Not verified items and why.
6. Minimal remediation with regression tests for each P0/P1.
