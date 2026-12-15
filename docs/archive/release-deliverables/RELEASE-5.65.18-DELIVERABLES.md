# Release 5.65.18 deliverables

Date: 10 December 2026

An operations patch. It removes the production monitor's dependency on a
hand-written root ssh config and brings the root-run monitor under the
supply-chain lock.

## Offsite backup check identity

`scripts/monitor-deployment.sh` now reads `OFFSITE_SSH_IDENTITY`. When it is set,
the offsite check passes `-i <key> -o IdentitiesOnly=yes` to its `ssh` call
instead of relying on whatever the invoking account's ssh config happens to say.

Why it matters: `ocr-monitor.service` runs as `root`, so the offsite check was
passing only because root carried a manual `/root/.ssh/config` entry pointing at
the deploy user's backup key. That config is invisible to review, survives no
release, and would disappear with a rebuilt host. The override is recorded in the
root-only env file the unit already reads (`/etc/opencyberrange/monitor.env`), so
the identity is explicit and reviewable.

`docs/OPERATIONS-MONITORING.md` documents the variable in the env template and
notes the key must be readable by the account that runs the timer.

## Supply-chain coverage

The lock now covers the files that run as root on a host but were not locked:

- `scripts/monitor-deployment.sh`
- `deploy/systemd/ocr-monitor.service`
- `deploy/systemd/ocr-monitor.timer`

A change to any of them now fails the lock check until the lock is regenerated
and signed, the same as the deploy scripts.

## Verification

- `bash -n scripts/monitor-deployment.sh` passes.
- Backend and frontend behaviour is unchanged; the full suites run in CI.
- Signed supply-chain lock covers 911 files and 223 lab hashes.
- OpenAPI export (543 paths / 607 operations), documentation map,
  content-alignment, publication audit, and release-proof gates pass.

## Deployment

No migrations. Alembic stays at `0080_beginning_level_names`. Both images are
rebuilt for the version bump.

One host step remains on production, because it needs root: set
`OFFSITE_SSH_IDENTITY` in `/etc/opencyberrange/monitor.env`, run the monitor once,
and confirm the offsite check passes without the root ssh config.

Development's `ocr-monitor.timer` is still not installed; that is a separate
`sudo` install.
