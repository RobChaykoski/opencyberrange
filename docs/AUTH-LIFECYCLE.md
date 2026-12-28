# Authentication lifecycle

This page documents session, refresh-token, MFA, reauthentication, and password
hash controls. It is the operator and engineering reference for
`app/services/auth_sessions.py`, `app/services/mfa.py`,
`app/services/reauth.py`, and `app/auth.py`.

## Sessions and refresh-token rotation

A successful login creates a server-side `auth_sessions` row and a rotating
refresh token. The access JWT carries the session id (`sid`). The session binds
the tenant captured at login, the MFA timestamp, the reauthentication timestamp,
and device metadata.

- Access tokens are short-lived JWTs.
- Refresh tokens are opaque `ocr_rt_<id>_<secret>` values. Only the SHA-256 hash
  is stored.
- `POST /api/auth/refresh` consumes the presented refresh token and issues a new
  access/refresh pair. The new refresh token belongs to the same rotation family.
- A refresh token is single-use. Presenting a rotated token is treated as theft:
  the **whole family and the bound session are revoked**, a `critical`
  `auth.refresh_reuse` event is written, and the request returns `401`.
- `POST /api/auth/logout` revokes the session and its refresh family.
- `GET /api/auth/sessions` lists active sessions; `DELETE
  /api/auth/sessions/{id}` revokes one; `POST /api/auth/sessions/revoke-all`
  revokes all.

Token lifetime settings:

| Setting | Default | Purpose |
|---|---|---|
| `JWT_EXPIRATION_HOURS` | 1 | Access-token lifetime (15-60 minute target; refresh rotates) |
| `refresh_token_days` | 30 | Session and refresh-token lifetime |
| `SESSION_MAX_PER_USER` | 10 | Oldest sessions are revoked beyond this |

## Session-bound tenant context

The tenant is **not** read from the JWT. `get_current_user()` loads the session
and uses `session.institution_id`. If the account's `users.institution_id` has
changed since the session was created, the session is revoked and the request
returns `401` with `X-Session-Invalid: true`.

Legacy tokens without a `sid` claim remain valid only until their short access
token expires; they do not satisfy a reauthentication check.

## TOTP recovery-code lifecycle

Recovery codes:

- are generated in sets of 10 by default (`mfa_recovery_code_count`);
- are stored as Argon2id hashes, with legacy SHA-256 rows still accepted and
  migrated on the next successful use;
- are single-use and consumed under a row lock;
- expire after `mfa_recovery_code_ttl_days` (default 365);
- are replaced as a set when regenerated, invalidating every old code;
- are cleared when MFA is disabled or reset;
- return a `remaining` count and a `rotate_recommended` hint at 2 or fewer.

Generation requires a recent password + MFA reauthentication. The response
contains `codes`, `remaining`, and `expires_at`; the plaintext codes are shown
exactly once.

### TOTP replay and secret encryption

- A TOTP code is accepted at most once. The accepted timestep is stored in
  `users.mfa_last_used_step`; a code at or below that step is rejected and
  recorded as `auth.totp_replay_rejected`.
- TOTP secrets are Fernet-encrypted at rest. A startup pass re-encrypts any
  legacy plaintext rows; the read path still tolerates a legacy row so a
  deployment cannot lock out an enrolled user during the transition.
- A recovery-code login is a lost-device signal. It is recorded as a warning
  security event and the account address receives a best-effort security notice
  (`notify_recovery_code_used`, template `mail_template_recovery_code_used_*`)
  with the remaining code count and a link to Profile → Security & privacy to
  generate a new set. The same notice is queued when a recovery code is
  consumed by step-up verification, reauthentication, or an administrator's
  MFA-reset reauthentication. The message never contains a code.

## MFA brute-force throttling

MFA failures use a separate counter from password lockout:

| Setting | Default | Purpose |
|---|---|---|
| `mfa_max_failed_attempts` | 5 | Bad TOTP/recovery attempts before lock |
| `mfa_lockout_minutes` | 15 | Lock duration |

`429 Too Many Requests` is returned with `Retry-After` and
`X-MFA-Locked: true`. A successful challenge resets the counter. A lock event
(`auth.mfa_locked`) is written at the threshold. This prevents a stolen password
from exhausting the account's password lockout with bad second-factor guesses.

## MFA reset authorization

`POST /api/admin/users/{id}/mfa/reset` is the supported lost-authenticator path.

It requires:

- the `mfa.reset` permission (admin only by default);
- the operator's current password and MFA code (reauthentication);
- a reason of at least 10 characters;
- same-tenant visibility for institution admins.

It clears the target's TOTP secret, MFA flag, recovery codes, and MFA counters,
revokes every target session and refresh family, revokes outstanding JWTs, and
writes a `critical` `auth.mfa_reset` event plus the admin audit action. There is
no unauthenticated MFA reset endpoint.

## Mandatory MFA for privileged local accounts

`mfa_required_roles` (default `admin,instructor`) names the roles that must hold
a second factor before a local password session can use the platform.

- The check runs on every authenticated request against the server-side
  session, so a role change takes effect immediately, not at the next login.
- It applies to password sessions only (`created_by="login"`). SSO sessions are
  exempt because the identity provider owns their MFA policy; first-run
  `setup` sessions are exempt so the wizard can finish.
- A gated login still succeeds, so enrollment is possible. The response carries
  `mfa_enrollment_required: true`, and every route other than `/api/auth/me`,
  `/api/auth/logout`, `/api/auth/refresh`, `/api/auth/reauth`, the session
  list/revoke endpoints, and `/api/auth/mfa/*` returns `403` with
  `X-MFA-Enrollment-Required: true`.
- The front end sends the account to Profile → Security, where the existing
  TOTP enrollment flow completes. The axios interceptor also redirects on a
  gated `403`, so the account cannot wander into a broken session.
- An empty value disables the requirement. Changing roles back to a
  non-privileged role releases the gate.

The rule is covered by `tests/test_mfa_policy.py` (privileged enrollment,
student exemption, empty setting, and SSO exemption).

## Passkeys (WebAuthn)

`webauthn_enabled` (default off) adds passkey registration and sign-in under
`/api/auth/webauthn/*`. The full design is in
[Authentication hardening](AUTH-HARDENING-6.0.md).

- Registration and credential removal require recent reauthentication.
- Challenges are server-side, single-use, and expire after five minutes.
- A passkey counts as a second factor; `mfa_enabled` still means TOTP.
- A passkey-only account cannot sign in with a password alone.
- Sign-in issues the same session and rotating refresh token as the password
  flow, so tenant binding, revocation, and reauthentication are unchanged.
- Removing the last credential is refused unless TOTP is enabled.

## Forced reauthentication

A login starts a `reauth_at` window (`reauth_window_minutes`, default 15).
`POST /api/auth/reauth` verifies the current password and, when enabled, a TOTP
or recovery code, then refreshes that timestamp.

The following operations require a recent reauthentication and return `403` with
`X-Reauth-Required: true` and `X-Reauth-Purpose` otherwise:

- account export and account deletion;
- consent grant/revoke;
- portfolio share creation/revocation;
- MFA enrollment, disable, and recovery-code generation;
- role permission changes, role assignment, user creation/update;
- service-identity creation/revocation;
- break-glass request/approve/revoke/review;
- every export handled by the data-label middleware.

The frontend opens a reauthentication dialog on the `X-Reauth-Required` header.

## Self-service password reset

`POST /api/auth/forgot-password` accepts an email address and always returns the
same message. If the address belongs to an active, approved local account, the
platform emails a one-time link from the configurable
`mail_template_password_reset_*` template. SSO-only accounts, unapproved
accounts, and inactive accounts receive nothing.

The link is a 30-minute JWT scoped to `password_reset`, not an access token. It
carries a fingerprint of the current password hash, so it is effectively
single-use: any password change replaces the hash and invalidates the link.
`POST /api/auth/reset-password` applies the normal password policy (including
the stricter instructor/admin policy and breach check), unlocks the account,
clears a forced password change, and revokes every existing session. Both
endpoints are rate-limited (3/minute and 5/minute per IP).

## Argon2id parameters and recurring rehash

New passwords use Argon2id with explicit parameters:

| Parameter | Value |
|---|---|
| `time_cost` | 3 |
| `memory_cost` | 65536 KiB (64 MiB) |
| `parallelism` | 4 |
| `hash_len` | 32 bytes |
| `salt_len` | 16 bytes |

They are configurable through `ARGON2_*` environment variables. Bcrypt remains a
verification-only legacy adapter.

On successful login:

1. A bcrypt or legacy hash is upgraded to Argon2id.
2. `pwdlib` checks whether the existing Argon2id hash needs rehashing because a
   parameter changed.
3. A hash older than `password_rehash_days` (default 365) is rehashed.
4. `users.password_rehashed_at` is stamped and an `auth.password_rehashed`
   event records the parameter set.

All password writes (registration, admin create/reset, change password,
self-service reset, setup, SSO provisioning, service identities) stamp the
policy timestamp.

## Rate limits and event windows

Per-IP login and registration limits apply at the router. Normally:

| Endpoint | Per-IP limit |
|---|---|
| Login | 10/minute |
| Registration | 5/minute; 30/hour; 100/day |

An active, non-archived competition is the platform's scheduled event. From
`EVENT_BURST_BUFFER_MINUTES` (default 30) before `start_at` until the same
margin after `end_at`, the limits relax to:

| Endpoint | Event-window limit |
|---|---|
| Login | 40/minute |
| Registration | 20/minute; 120/hour; 400/day |

The check runs per request and is cached per worker for 20 seconds, so moving a
competition in the admin UI takes effect without a restart. A database failure
falls back to the strict limits. `LOGIN_RATE_LIMIT` and
`LOGIN_BURST_RATE_LIMIT` override the login values; the invite-code and
approval gates still decide who may register.

## Tests

`tests/test_auth_lifecycle.py` covers refresh rotation/reuse, tenant-bound
sessions, export reauthentication, recovery-code single-use/expiry, MFA
brute-force lock, admin MFA reset authorization, and Argon2id rehash.

`tests/test_mfa.py` covers enrollment, QR generation, and login enforcement.
