# Token storage rationale

Why access and refresh tokens live in `localStorage`, what that choice assumes,
and what would change it. This page exists so the same review comment gets one
answer instead of a new debate each time.

## Current design

| Token | Storage | Lifetime | Notes |
|---|---|---|---|
| Access token | `localStorage.token` | **24 hours** (`JWT_EXPIRATION_HOURS`) | Sent as a bearer header |
| Refresh token | `localStorage.refresh_token` | **30 days** (`REFRESH_TOKEN_DAYS`) | Rotates on use; reuse is detected |
| Wiki session | HttpOnly cookie | Short, path-scoped | JavaScript never sees it |
| Impersonation | `sessionStorage` | Until exit | Holds the original admin session; no refresh token |

## Why it was chosen

- The SPA is served from the same origin as the API, but the deployment also
  supports split origins for the wiki. A bearer header works in every layout
  without CSRF tokens.
- SSO and LTI flows return to the SPA with a token; a cookie-only design would
  need a second callback path.
- Bearer authentication removes CSRF as a class: a cross-site form post carries no
  `Authorization` header.

## Threat model

**Assumed attacker:** someone who can execute script in the app origin, or read
the browser's storage after a compromise.

**That attacker gets:** the access token (24 hours) and the refresh token (30
days), unless the session is revoked first.

**Compensating controls today:**

- CSP with a hash-pinned inline script; no `unsafe-eval`.
- All rendered HTML passes DOMPurify; workbook Markdown is sanitized before the
  wiki build.
- No third-party scripts in the SPA.
- Refresh rotation with reuse detection; a stolen refresh token that is used twice
  invalidates the family.
- Session revocation through `security_version`; logout revokes server-side.
- Per-user session limit (10) and audit events for exports and impersonation.
- The wiki runs on a separate origin where configured; the wiki cookie is HttpOnly.

**Residual risk:** script execution in the SPA origin is equivalent to account
takeover for up to the token lifetime. The controls reduce the likelihood; they do
not reduce the impact.

## The honest weakness

**24 hours is not a short access-token lifetime.** The documentation elsewhere
calls it short; that is inaccurate. A stolen access token is usable for a day
unless the session is revoked. This is the strongest argument for the migration
below, stronger than the storage location itself.

## What would change the decision

Move to the cookie design if any of these becomes true:

- a third-party script is added to the SPA;
- the CSP loses its script hash or gains `unsafe-inline`;
- the wiki returns to the same origin by default;
- an institutional review requires HttpOnly refresh tokens as a condition.

## Migration path

1. **Access token in memory**, not storage. A reload re-authenticates through the
   refresh endpoint.
2. **Refresh token in an HttpOnly, `Secure`, `SameSite=Strict` cookie** scoped to
   `/api/auth/refresh`.
3. **CSRF defence** for the refresh endpoint: `SameSite=Strict` plus an
   `Origin` check; no token needed for the other API calls because they use the
   in-memory bearer.
4. **SSO and LTI callbacks** issue the refresh cookie on the same response that
   currently returns tokens.
5. **Tests**: reload keeps the session; a cross-site POST to refresh is rejected;
   logout clears the cookie; revocation still wins.

## Decision

Accepted for now, with the 24-hour access token recorded as the residual risk.
The migration is a Release 6 design item, not a patch: it touches SSO, LTI,
impersonation, and every test that reads `localStorage`.
