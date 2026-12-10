# Release 5.65.19 deliverables

Date: 10 December 2026

A security patch. Local administrator and instructor accounts must hold a
second factor before their password session can use the platform.

## Mandatory MFA enrollment

A new setting, `mfa_required_roles` (default `admin,instructor`), names the
roles that must enroll a second factor.

- The check runs on every authenticated request against the server-side
  session, so a role change takes effect immediately rather than at the next
  login.
- It applies to local password sessions. SSO sessions are exempt because the
  identity provider owns their MFA policy; first-run `setup` sessions are
  exempt so the wizard can finish.
- A gated login still succeeds, so enrollment is possible. The response carries
  `mfa_enrollment_required: true`, and every route other than `/api/auth/me`,
  `/api/auth/logout`, `/api/auth/refresh`, `/api/auth/reauth`, the session
  endpoints, and `/api/auth/mfa/*` returns `403` with
  `X-MFA-Enrollment-Required: true`.
- The login page routes a gated account to Profile → Security, and the axios
  interceptor also redirects a gated `403` so the account cannot wander into a
  broken session.
- `mfa_required_roles` is editable in Admin → Sign-in, sessions, and MFA. An
  empty value disables the requirement.

## Upgrade note

After deployment, an `admin` or `instructor` account that has not enrolled MFA
is sent to Profile → Security on its next request. Enrollment uses the existing
TOTP flow, and recovery-codes generation is unchanged.

If the only administrator is locked out because the authenticator is lost, use
the supported `POST /api/admin/users/{id}/mfa/reset` path from another
administrator, or the host-side break-glass procedure. Enroll an authenticator
before the deploy if the deployment has a single local administrator.

## Verification

- Backend: the new `tests/test_mfa_policy.py` covers privileged enrollment, the
  student and SSO exemptions, and the empty setting. The full suite runs in CI.
- Frontend: 133 passed; the production build succeeds.
- `npm audit`: 0 vulnerabilities.
- Signed supply-chain lock covers 911 files and 223 lab hashes.
- OpenAPI export (543 paths / 607 operations), documentation map,
  content-alignment, publication audit, and release-proof gates pass.

## Deployment

No migrations. Alembic stays at `0080_beginning_level_names`. Both images are
rebuilt for the version bump. The wiki rebuild is unaffected by the policy.
