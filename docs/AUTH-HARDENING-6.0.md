# Authentication hardening for Release 6.0

Status: **phase 1 shipped in 5.65.19**, phase 2 implemented behind
`webauthn_enabled` in the same release, and recovery-code-used notifications
implemented. This page is the engineering reference for the 6.0 authentication
work. It extends
[Authentication lifecycle](AUTH-LIFECYCLE.md), which remains the reference for
sessions, TOTP, recovery codes, and reauthentication.

## Phase 1 — mandatory MFA (shipped 5.65.19)

Local `admin` and `instructor` password sessions must hold a second factor.
The policy lives in `mfa_required_roles` (default `admin,instructor`), is
checked per request against the server-side session, and exempts SSO and
first-run setup sessions. Gated accounts reach only the enrollment, session,
and `/me` endpoints until TOTP is verified. See
[Authentication lifecycle](AUTH-LIFECYCLE.md#mandatory-mfa-for-privileged-local-accounts).

## Phase 2 — passkeys (WebAuthn)

### Goal

Add phishing-resistant credentials that work as both a primary sign-in method
and a second factor, with TOTP and recovery codes remaining the fallback.

### Non-goals

- No passwordless-only mode in 6.0. TOTP and recovery codes stay.
- No cross-origin credential sharing. One relying party per deployment.
- No attestation policy. Attestation conveys little for a teaching platform
  and adds privacy and support cost; the server does not request it.

### Threat model

| Threat | Mitigation |
|---|---|
| Password phishing | A passkey assertion is bound to the origin; a proxy origin cannot complete it |
| Credential replay | Server-side challenge, single use, short TTL, bound to the session and user |
| Credential cloning | Signature counter regression is reported and the credential is flagged; a synced passkey (backup-eligible) is not treated as cloned |
| Stolen session | Passkey registration and removal require recent reauthentication |
| Lost device | TOTP plus recovery codes remain; an administrator can reset the account |
| SSO confusion | Passkeys are a local-account factor; SSO sessions keep the IdP policy |

### Relying party configuration

- `WEBAUTHN_RP_ID` defaults to the host of `PUBLIC_URL` (no scheme or port).
- `WEBAUTHN_ORIGIN` defaults to `PUBLIC_URL` and must match exactly.
- Both are settings, so an institution that changes its hostname does not have
  to rebuild. A mismatch fails closed with a clear error.

### Credential model (migration `0081`)

`webauthn_credentials`:

| Column | Type | Notes |
|---|---|---|
| `id` | integer PK | |
| `user_id` | FK users, cascade | indexed |
| `credential_id` | bytea, unique | as returned by the authenticator |
| `public_key` | bytea | COSE key |
| `sign_count` | integer | last accepted counter |
| `transports` | text | JSON array of hints |
| `aaguid` | text | authenticator model |
| `label` | varchar(80) | user-assigned name |
| `backup_eligible` | boolean | synced passkey hint |
| `backup_state` | boolean | currently backed up |
| `created_at`, `last_used_at` | timestamps | |
| `disabled_at` | timestamp, nullable | soft removal, keeps the audit trail |

`webauthn_challenges`:

| Column | Type | Notes |
|---|---|---|
| `id` | string PK | random |
| `user_id` | FK users, nullable | null for discoverable sign-in |
| `session_id` | string, nullable | binds registration to the current session |
| `purpose` | varchar(16) | `register` or `authenticate` |
| `challenge` | bytea | |
| `expires_at` | timestamp | 5 minutes |
| `consumed_at` | timestamp, nullable | single use |

Expired rows are deleted opportunistically; no scheduler dependency.

### Endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/auth/webauthn/register/begin` | options; requires recent reauth |
| `POST` | `/api/auth/webauthn/register/complete` | verify and store; requires recent reauth |
| `POST` | `/api/auth/webauthn/login/begin` | options; username optional for discoverable credentials |
| `POST` | `/api/auth/webauthn/login/complete` | verify, then issue the session through the same path as password login |
| `GET` | `/api/auth/webauthn/credentials` | list the account's credentials |
| `DELETE` | `/api/auth/webauthn/credentials/{id}` | remove one; requires recent reauth |

Both `begin` endpoints set `Cache-Control: no-store`. A failed assertion never
reveals whether an account exists: `login/begin` without a username returns a
challenge and an empty allow-list.

### Second-factor semantics

`mfa_enabled` keeps meaning TOTP. A new helper, `has_second_factor(user)`,
returns true when TOTP is enabled **or** the account has at least one enabled
passkey. The privileged-role policy and the `X-MFA-Required` login gate use
that helper.

Password login with passkeys:

1. Password verifies.
2. If the account has passkeys and no TOTP code was supplied, the response is
   `401` with `X-WebAuthn-Required: true` and a challenge (or the client calls
   `login/begin`).
3. The assertion completes and the session is issued with
   `mfa_verified_at` set.

A passkey-only account (no TOTP) satisfies the 6.0 policy and is not forced
into TOTP enrollment.

### Recovery-code delivery

The codes are still shown once and never emailed by default. Phase 2 adds:

- a **Download codes** action that writes a plain-text file in the browser,
  generated client-side from the one-time response;
- a required **I have stored these codes** confirmation before the dialog can
  close;
- a `recovery_codes_acknowledged_at` column so the profile can warn when codes
  were generated but not confirmed;
- regeneration stays behind recent reauthentication.

Code-set email delivery is deliberately out of scope: it turns the mailbox into
a second factor and duplicates the password-reset channel.

### Recovery-code used notification

The recovery code itself is never emailed. When a code is consumed, the account
address receives a best-effort security notice:

- sent on recovery-code login, step-up `/api/auth/mfa/recovery-codes/verify`,
  reauthentication, and the administrator MFA-reset reauthentication when the
  operator used a recovery code;
- states how many unused codes remain and links to Profile → Security &
  privacy to generate a new set;
- is controlled by `notify_recovery_code_used` (default on), with editable
  `mail_template_recovery_code_used_subject` / `..._body` templates;
- never includes a code and never delays or blocks the authentication result.

Covered by `tests/test_mail.py` template rendering and
`tests/test_mfa.py` login/verify/task tests.

### SSO

SSO sessions remain exempt from the local policy. If an institution wants
passkeys for SSO accounts, the IdP owns that decision (Authentik already
supports WebAuthn). The local break-glass administrator uses a passkey or TOTP.

### Rollout

1. Ship the model, endpoints, and tests behind `webauthn_enabled` (default
   off). Nothing changes for existing accounts.
2. Enable on development, register a platform passkey, and confirm the login
   and policy paths.
3. Enable on production after the operator registers at least one passkey and
   keeps TOTP as a fallback.
4. Default on in the 6.0 release once the drill is recorded.

### Test plan

- Registration begin/complete with a software authenticator fixture.
- Challenge reuse, expiry, and wrong-origin rejection.
- Assertion with a counter regression (flagged, not silently accepted).
- Passkey satisfies the privileged policy without TOTP.
- Discoverable sign-in without a username does not leak account existence.
- Credential removal requires recent reauthentication.
- SSO sessions remain unaffected.
- Recovery-code acknowledgement state.

### Open decisions

- **Library.** Prefer `webauthn` (py_webauthn) if its licence and maintenance
  record pass the dependency review; otherwise implement the subset in-house.
  This needs a licence check and a lock update before any code depends on it.
- **Conditional UI.** Whether to add `autocomplete="webauthn"` on the username
  field in 6.0 or a later patch.
- **Passkey-only accounts.** Whether the UI should let an account remove its
  last passkey when TOTP is absent. Recommended: refuse, and require TOTP or a
  replacement passkey first.
