# Judge quick start

**Release baseline:** signed tag `v5.65.90` (`5ed8536a`).
**Target:** evaluate the core learner, instructor, and evidence loop without
needing to know the codebase.

## 1. Choose how to run it

- **Hosted/demo instance (fastest):** use the URL and synthetic demo account
  provided by the project team for the event. Credentials are not stored in this
  repository.
- **Local evaluation host:** follow [INSTALLATION.md](INSTALLATION.md) and the
  [README quick start](../README.md#quick-start). Budget time for Docker image
  downloads/builds; a full installation is not instant on a cold host.

## 2. Minimum things to look for

1. Sign in with the synthetic learner account and open **Exercises**.
2. Filter to the public catalogue and launch the beginner
   `beginning-cybersecurity-1-1-rangebox-first-steps` lab.
3. Open the workbook beside the lab, read the objectives, and follow the steps.
4. Submit the flag (or an intentionally wrong one to see the error state).
5. Review the profile/evidence area for the completion record.
6. Sign in as an instructor and inspect course assignments, progress, and
   reports.
7. Sign in as an administrator (if provided) and confirm system health and
   release status are visible.

## 3. What success looks like

- A lab starts and the RangeBox/VNC or VPN path connects.
- The workbook content matches the exercise.
- Flag submission gives immediate, specific feedback.
- The completion is recorded without exposing another learner's data.
- The release version shown by the UI/API matches `v5.65.90`.

## 4. Reset and shutdown

- For a disposable evaluation stack, follow the operator instructions for that
  deployment. Do not run destructive database or Docker cleanup commands on a
  shared host.
- The repository's backup/restore procedure is in
  [docs/BACKUP-RESTORE-TEST.md](../docs/BACKUP-RESTORE-TEST.md); deployment and
  recovery commands are in [docs/DEPLOYMENT-RUNBOOK.md](../docs/DEPLOYMENT-RUNBOOK.md).

## 5. Where the evidence lives

- [TESTING-AND-VALIDATION.md](TESTING-AND-VALIDATION.md) — what ran and what
  did not.
- [LEARNING-OUTCOMES-EVIDENCE-MATRIX.md](LEARNING-OUTCOMES-EVIDENCE-MATRIX.md) —
  selected labs and assessment evidence.
- `platform/backend/tests/`, `platform/frontend/src/**/__tests__/`,
  `platform/tester/manifests/` — executable tests and lab contracts.
- `.github/workflows/` — CI, quality, security, documentation, and release gates.

## 6. Known limitations to weigh

Read [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md) before scoring the
reproducibility or security categories. In particular, this is a self-hosted
single-host profile, the live harness has not been run on every lab in front of
you, and the project has no independent penetration test or accessibility
certification yet.
