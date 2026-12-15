# Release 5.65.0 deliverables

Date: 2026-12-03

Replaces the operator user-management shell script with a CLI that runs inside
the backend and uses the application's own security primitives. This was the
last open P0 item in the December code review.

## Why

`platform/scripts/manage-users.sh` wrote the new password to
`.backups/user-management.log` in plaintext, hashed with bcrypt instead of the
application's Argon2id, interpolated usernames and passwords into `psql`, wrote
no audit event, and reset `hashed_password` directly — so outstanding sessions
survived a password reset.

## What replaced it

`platform/backend/app/scripts/manage_users.py`:

| Operation | Behaviour |
|---|---|
| `list` | id, username, role, active, locked, MFA; optional `--role` / `--disabled` |
| `reset-password` | prompt or `--password-stdin` or `--generate`; app policy, breach check, Argon2id, unlock, force rotation for privileged accounts |
| `set-role` | `student`, `instructor`, `admin`; bumps `security_version` and revokes sessions |
| `disable` / `enable` | toggles `is_active`, revokes sessions, refuses to remove the last active admin |
| `unlock` | clears the lockout counters |

Safety properties:

- Passwords never arrive through argv (the process table and shell history are
  readable), and nothing is written to a log file.
- `set_user_password()` is the same function the web app uses, so the hash is
  Argon2id and `security_version` is bumped.
- `revoke_all_user_tokens()` runs after a reset or role change, which is what
  makes the reset actually end existing sessions.
- Every action writes a `security_events` row (`auth.password_reset`,
  `auth.role_changed`, `auth.account_disabled`, `auth.account_enabled`,
  `auth.account_unlocked`) with the host operator recorded. Audit failure
  warns but never undoes a completed password change.
- The last active administrator cannot be demoted or disabled.

`platform/scripts/manage-users.sh` is now a menu over
`docker compose exec backend python -m app.scripts.manage_users`, with direct
pass-through for scripted use.

## Deploy script fix

`deploy-updates.sh` aborted with `SUDO_USER: unbound variable` under `set -u`
when run without sudo — the documented development path. Every reference is now
`${SUDO_USER:-}`. This was hit live while deploying 5.64.1.

## Verification

- New `tests/test_manage_users_cli.py`: **11 passed** — generated passwords meet
  policy, unknown roles and last-admin changes are refused, a reset revokes
  sessions and writes an audit row that contains no password, non-interactive
  stdin without `--generate` is refused.
- Backend suite: **854 passed, 643 skipped**.
- Live check on the development backend against a throwaway account:
  - `list` rendered the account;
  - `reset-password --generate` produced a working password;
  - the stored hash verifies and is `argon2id`;
  - `security_version` advanced from 1 to 2;
  - `must_change_password` is true;
  - the `auth.password_reset` row records `sessions_revoked: true`.
- `bash -n` clean for both shell scripts.
- No database migration; Alembic head remains `0080_beginning_level_names`.

## Note

The live check caught one defect before release: `getpass.getuser()` raises
`OSError` inside `docker exec` when `USER`/`LOGNAME` are unset, which aborted the
CLI after the password commit. Operator attribution now falls back through
`OC_OPERATOR`, `SUDO_USER`, `USER`, `LOGNAME`, then `unknown`.
