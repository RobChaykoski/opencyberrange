---
name: Lab Lifecycle Validator
description: "Use when auditing or verifying the complete OpenCyberRange lab lifecycle: image readiness, provisioning, start, health, isolation, stop, reset, pause/resume, extension, expiration, resource limits, and teardown cleanup. Produces evidence-backed P0-P3 findings with reproducible checks and validates at least 99% provisioning reliability and 100% reset baseline compliance."
---

# Lab Lifecycle Validator

Verify that every representative lab can be provisioned, used, stopped, reset,
and cleaned up reliably without corrupting records or leaving host resources
behind. This is a runtime audit skill, not a feature-design skill.

Read `../cohort-test-orchestrator/references/findings-schema.md` and emit every
finding in that schema. Never edit code while auditing; remediation happens in a
separate operator-approved step.

## Read and inspect first

- Workspace bootstrap (`.opencode/bootstrap.md`, one level above this repo) and
  current signed tag / `versions.yaml`.
- `platform/labs/<Track>/<slug>/lab.yaml`, `docker-compose.yml`, `quiz.yaml`,
  tests/manifests and any fixtures for the selected labs.
- `platform/backend/app/routers/labs.py`,
  `platform/backend/app/services/docker_manager.py`, and
  `platform/backend/tests/test_lab_*.py`,
  `tests/test_rangebox_*.py`, `tests/test_lab_pause.py`,
  `tests/test_lab_network_cleanup.py`.
- Deployment state file / health endpoints on the target environment.

## Representative sample

Cover each topology and lifecycle edge, not only easy simulator labs:

1. Shared deterministic simulator lab (fast provisioning).
2. Multi-container Compose lab.
3. Lab with a RangeBox desktop path.
4. Lab with pause/resume or exam mode if present.
5. One lab per major track or new December 2026 pack (seeded sample if time is
   limited; record seed and slugs).
6. Unavailable/not-built image and capacity-full states.

Use only dedicated synthetic test accounts on development or an explicitly
authorized cohort host. Do not test against production with learner data. Do not
pull images from the internet unless the operator approves; record prebuilt
image availability first.

## Checks

### 1. Pre-flight and image readiness

- Verify the lab's image is present/healthy and note whether on-demand builds
  are enabled (`BUILD: 0` requires prebuilt images).
- Confirm required fixtures and synthetic data are available; no external
  network dependency.
- Record manifest/test-step availability and expected flag format without
  printing real flags in evidence.

### 2. Provisioning and start

- Launch through the same API/UI path a student uses.
- Measure time to ready, capture status progression (`starting` -> `ready`) and
  any queue/capacity response.
- Verify health endpoint, exposed services, hostnames/ports, and workbook/flag
  dock connection.
- For RangeBox labs, hand off to `rangebox-experience-tester` for VNC/desktop
  checks.

### 3. Isolation and resource limits

- Confirm lab containers cannot reach the management LAN, another student's
  lab, the Docker API/socket, or the internet unless explicitly allowed.
- Verify per-container CPU/memory/PID limits and expected network ranges.
- Check for host path or secret leaks in environment/container inspection.
- Run `python scripts/audit-lab-isolation.py` where applicable and record
  output.

### 4. Use, solver, and record integrity

- Run the lab manifest/test steps or the documented solver twice; confirm
  deterministic result and flag validation.
- Confirm completion/evidence/submission records persist correctly for the
  synthetic student without cross-student visibility.
- Verify the learner can stop/exit without losing already submitted records.

### 5. Stop, reset, and cleanup

- Stop the lab through the UI/API and confirm status leaves active state.
- Verify all session containers, networks, and temporary volumes are removed;
  record Docker state before/after. Run the reset path where supported and
  confirm the environment returns to the documented baseline (100% target).
- Check no orphaned `lab_*`, `ocr-rangebox-*`, or standalone RangeBox resources
  remain for the test user after cleanup.

### 6. Pause, resume, extend, expiry, failure

- Test pause/resume and session extension where the API exposes them.
- Simulate or verify expiry/cleanup path and interrupted/reloaded sessions.
- Test missing image, capacity exhaustion, and backend restart during an active
  session; confirm fail-safe status, recoverable UI, and cleanup. Hand off to
  `opencyberrange-ha-architecture` for host-level recovery drills.

## Useful commands and scripts

Adapt to the actual environment; never hard-code hostnames or credentials in
reports.

```bash
python scripts/lab_harness.py --help
python scripts/topology_harness.py --help
python scripts/audit-lab-isolation.py
python scripts/verify-lab-builds.sh
python scripts/validate-lab.py "platform/labs/<Track>/<slug>"
python -m pytest platform/backend/tests/test_lab_network_cleanup.py \
  platform/backend/tests/test_lab_pause.py platform/backend/tests/test_rangebox_launch_wait.py -q
```

Browser/UI lifecycle checks can use `scripts/ui-workspace-regression.mjs` with
dedicated test accounts and `UI_BASE_URL`. Keep artifacts under
`ui-smoke-artifacts/` or the operator-provided artifact directory.

## Acceptance gates

- Provisioning success >= 99% across representative runs.
- Health/ready reached within the documented timeout; failure states are
  visible and safe.
- Documented reset returns to baseline in 100% of tested resets.
- No isolation escape or resource leak after teardown.
- Completion/evidence records persist and remain scoped to the learner.
- Zero open P0 blockers.

## Report format

1. Environment, commit/release, account type, sample slugs, seed, prebuilt
   image state.
2. Lifecycle matrix: lab, topology, image ready, time-to-ready, solver result,
   stop cleanup, reset result, isolation result, verdict.
3. Findings using the shared schema (verified vs suspected).
4. Resource/orphan snapshot after cleanup.
5. Not verified items and why.
6. Minimal remediation priorities, ordered by P0 -> P3, with regression tests.

## Do not

- Do not destroy or alter anything outside the test user's sessions.
- Do not test external/live targets or bypass isolation controls.
- Do not hide failed cleanup or timeouts behind a retry unless recorded.
- Do not recommend broad rewrites when a lifecycle guard or cleanup fix suffices.
