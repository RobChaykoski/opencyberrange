# OAuth and OpenID Connect: Redirects, State, and Token Trust

## Before You Begin

- [ ] You have completed **Secure Authentication**
- [ ] You have the exercise panel open
- [ ] You can edit a URL in the browser, or use `curl`
- [ ] You will use only the fictional Community ID provider
- [ ] You will not test redirect URI handling against a real provider

!!! note "OAuth is delegation, not authentication by itself"
    OAuth grants an application limited access to a resource. OpenID Connect
    adds an identity layer. Both depend on the client and provider validating
    redirects, state, codes, and tokens.

## Scenario

A community centre has started using **Community ID**, a fictional single
sign-on provider, for a new volunteer portal. The portal team registered the
client in a hurry.

The client accepts any redirect URI, includes a predictable `state` value, and
does not validate that the returned `state` belongs to the request it started.
It also does not use PKCE. Your job is to see where the authorization code can
be delivered, exchange it for an access token, and read the victim's profile.

## Background

| Term | Meaning |
|---|---|
| **Client** | The application asking to sign a user in, such as the volunteer portal. |
| **Provider** | The identity service that authenticates the user and issues codes or tokens. |
| **Redirect URI** | Where the provider sends the user after sign-in. It must be exact and pre-registered. |
| **State** | A per-request value that ties the callback to the request the client started. |
| **PKCE** | A proof key that stops a stolen authorization code from being redeemed by someone else. |
| **Access token** | A bearer credential for an API. It must be audience-bound, short-lived, and protected. |

In the authorization-code flow:

1. The client sends the user to the provider with `client_id`, `redirect_uri`,
   `response_type=code`, and `state`.
2. The user signs in and consents.
3. The provider redirects to the registered `redirect_uri` with a short-lived
   `code` and the same `state`.
4. The client verifies `state` and exchanges the code for tokens.
5. The client calls the resource server with the access token.

## Walkthrough

### Step 1: Start the sign-in flow

Open:

```text
http://identity-oauth.lab:8080/
```

Choose **Continue**. Look at the address bar. The provider URL contains:

```text
/authorize?client_id=community-portal
&redirect_uri=http://identity-oauth.lab:8080/callback
&response_type=code
&state=demo-state
```

The debug panel on the page shows that the client accepts any `redirect_uri`,
sends a fixed `state` value, does not check the returned value, and does not use
PKCE.

### Step 2: Change the callback

Replace the callback with the simulated attacker page:

```text
http://identity-oauth.lab:8080/attacker
```

The full URL becomes:

```text
http://identity-oauth.lab:8080/authorize?client_id=community-portal&redirect_uri=http://identity-oauth.lab:8080/attacker&response_type=code&state=demo-state
```

Open it. The provider accepts the new callback because there is no exact
allowlist.

### Step 3: Capture the code

The attacker page receives a code and displays it. The code was issued for the
victim, `amara`, but delivered to a callback the client did not intend to trust.

This is the core failure: the provider trusted the client's redirect URI. The
client also sent a `state` value but never checked that the callback carried the
value it expected for this request.

### Step 4: Exchange the code

Choose **Exchange the code**. The provider returns JSON:

```json
{
  "access_token": "ACCESS-TOKEN-amara-7f3a",
  "token_type": "Bearer",
  "expires_in": 3600,
  "scope": "profile"
}
```

Copy the `access_token` value.

### Step 5: Read the victim profile

Open:

```text
http://identity-oauth.lab:8080/me?access_token=ACCESS-TOKEN-amara-7f3a
```

The profile contains the training token. Copy the `OCR{...}` value into the flag
box.

!!! warning "A token in a URL is not a safe transport"
    This lab deliberately accepts `?access_token=...` so the failure is easy to
    see. Real clients must not put tokens in URLs: URLs land in browser history,
    proxy and server logs, `Referer` headers, and screenshots. Use the
    `Authorization: Bearer` header instead:

    ```bash
    curl -s -H 'Authorization: Bearer ACCESS-TOKEN-amara-7f3a' \
      http://identity-oauth.lab:8080/me
    ```

    The header keeps the credential out of the URL. It does not make a stolen
    token safe; short lifetimes, audience restriction, and proof-of-possession
    still matter.

### Step 6: Name the missing controls

The flow succeeded because:

- the provider accepted an unregistered redirect URI;
- the client sent a predictable `state` value and did not verify the returned
  value;
- the client did not use PKCE;
- the code was not bound tightly to the client and callback;
- the access token was accepted without a client-session check.

## Isolate the Failures

The full attack combines several weaknesses. Run each experiment separately so
you can name the control that failed rather than treating every weakness as
interchangeable.

| Experiment | Change | Expected observation | Control that failed |
|---|---|---|---|
| A | Send the same request with a registered callback and then with the attacker callback | The provider sends a code to the attacker callback | Redirect URI allowlist |
| B | Intercept a code and redeem it without the PKCE verifier | The token endpoint accepts a code it should reject | PKCE and code binding |
| C | Send a callback with a different `state` value | The client accepts a callback it did not initiate | State validation |

For each experiment, record:

1. the request you sent;
2. the component that made the decision;
3. the missing or failed control;
4. the security consequence.

Experiment A does not require a missing `state`. Experiment B does not replace
redirect URI validation. Experiment C is not fixed by PKCE. Keeping them
separate is the point.

## ID Token Validation

OpenID Connect adds an **ID token** to the token response. It is a signed JWT
with claims about the authentication event. Do not treat it as a profile
decoration; validate it before you trust any claim.

| Claim | Meaning | What to check |
|---|---|---|
| `iss` | Issuer | Exact match to the expected provider, not a lookalike |
| `aud` | Audience | Must include this client's `client_id` |
| `exp` | Expiration | Reject an expired token; allow only a small clock skew |
| `iat` | Issued at | Sanity-check it against the current time |
| `nonce` | Request binding | Must match the value the client sent in the authorization request |
| `sub` | Subject | Stable user identifier; do not treat it as an email or role |

A token can be validly signed and still be wrong for this client. Signature
verification is necessary but not sufficient. Check `iss`, `aud`, `exp`, and
`nonce` on every login.

### Guided validation exercise

Four synthetic ID tokens are shown by claim only. For each, decide whether the
client must accept or reject it, and name the check that decides.

| Token | `iss` | `aud` | `exp` | `nonce` | Signature |
|---|---|---|---|---|---|
| 1 | Community ID | `community-portal` | in 5 minutes | matches the request | valid, trusted key |
| 2 | Community ID | `community-portal` | 10 minutes ago | matches the request | valid, trusted key |
| 3 | Community ID | `another-client` | in 5 minutes | matches the request | valid, trusted key |
| 4 | Community ID | `community-portal` | in 5 minutes | matches the request | valid, unknown key |

Expected: token 1 is accepted; token 2 fails `exp`; token 3 fails `aud`; token 4
fails signature verification against the issuer's published keys.

Signature verification means:

1. read the `kid` from the token header;
2. fetch the issuer's JWKS over HTTPS and select that key;
3. reject an unexpected algorithm, including `none`;
4. verify the signature before reading any claim;
5. then apply the `iss`, `aud`, `exp`, `iat`, and `nonce` checks.

Never accept a key embedded in the token, and never skip verification because
the payload "looks right".

## Concept Check

??? question "Which claim binds the ID token to this client?"
    A. `iss`.  
    B. `aud`.  
    C. `exp`.  
    D. `sub`.

    **Correct answer: B.** `aud` is the audience. It must include this client's
    `client_id`. `iss` identifies the provider, `exp` limits the lifetime, and
    `sub` identifies the user.

## The Fixes

| Problem | Fix |
|---|---|
| Any redirect URI accepted | Register an exact allowlist and reject everything else, including lookalike hosts and open redirects |
| Predictable or unchecked `state` | Generate a random, single-use `state` value and verify it on the callback |
| Public client code theft | Use PKCE (`code_challenge` / `code_verifier`) |
| Reusable codes | Make codes short-lived and one-time, and bind them to the client |
| Token misuse | Validate issuer, audience, expiry, and scope; keep tokens out of URLs and scripts |
| Broad access | Request the smallest scope and use short token lifetimes |

## If You Do Not Have a Browser

Use `curl` to follow the same flow:

```bash
# Ask the provider to send a code to the attacker callback
curl -s -o /dev/null -w '%{redirect_url}' \
  'http://identity-oauth.lab:8080/authorize?client_id=community-portal&redirect_uri=http://identity-oauth.lab:8080/attacker&response_type=code&state=demo'

# Exchange the code
curl -s 'http://identity-oauth.lab:8080/token?code=AUTH-CODE-7f3a&client_id=community-portal'

# Read the profile
curl -s 'http://identity-oauth.lab:8080/me?access_token=ACCESS-TOKEN-amara-7f3a'

# Prefer the header in any real client
curl -s -H 'Authorization: Bearer ACCESS-TOKEN-amara-7f3a' \
  http://identity-oauth.lab:8080/me
```

## Analysis Questions

**1. Which parameter tells the provider where to send the user after sign-in?**

**2. Why must the redirect URI be an exact allowlist rather than a prefix or
pattern?**

**3. What does `state` protect against?**

**4. How does PKCE change the impact of a stolen authorization code?**

**5. Why is an access token described as a bearer credential?**

**6. Which ID token claims must the client validate, and what does each one
bind?**

**7. Why is `nonce` needed when `state` already exists?**

**8. Where should a browser-based client store tokens, and where should it not?**

**9. Why is an access token in a URL less safe than the same token in an
`Authorization` header?**

**10. Which experiment in this lab isolates the redirect URI control from
`state` and PKCE, and why?**

## Accessibility

- The flow is URL-driven. You can complete it with a keyboard and copy/paste.
- If editing a long URL is difficult, use the `curl` commands above.
- The debug panel is plain text and lists the missing controls.
- If a screen reader reads the URL poorly, use the `curl` path and read the
  response one field at a time.
