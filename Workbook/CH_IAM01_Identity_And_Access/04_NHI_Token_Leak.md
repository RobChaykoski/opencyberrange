# Non-Human Identity: Leaked TrailGuard Service Token

## Before You Begin

- [ ] Launched the exercise and opened the lab browser or a terminal
- [ ] `trailguard-nhi.lab` resolves to the target shown in the panel
- [ ] You can reach `http://trailguard-nhi.lab:8080`

## Scenario

TrailGuard AI reviews vendor evidence and exports client audit records. Its
worker runs as the non-human identity `svc-trailguard-bot`. Marcus Chen enabled
HTTP debug logging during the last rollout, and the logger wrote a live bearer
token into the service logs.

The internal audit API trusts the token without checking which workload is
presenting it. The token also carries more scope than the worker needs.

Your job is to find the credential, use it against the internal API, and read
the Trailline audit exceptions. Then explain how the identity and the logging
should have been designed.

## Your Objectives

- Read the service health page and note the identity's scopes
- Open the debug logs and find the leaked bearer token
- Call the audit API without a token and confirm the refusal
- Use the leaked token to read the audit records and capture the flag
- Distinguish audience restriction from workload binding
- Name the logging, scoping, and rotation controls that failed

## Background: Why a Leaked Token Matters

A bearer token is a capability. Anyone who holds it can use it until it expires
or is revoked. When the token belongs to a service identity, the attacker does
not need a password, MFA, or a session. They only need the string.

```text
level=debug component=trailguard msg="refreshing service token"
level=debug component=trailguard msg="Authorization: Bearer ocr-svc-..."
```

The defect is not only the logger. It is the combination of a secret in a log,
an API that accepts it from any workload, and scopes broader than the task.

## Walkthrough

### Step 1: Review the service identity

Open `http://trailguard-nhi.lab:8080`. The page lists
`svc-trailguard@trailline.internal` and its scopes: `audit:read`,
`audit:export`, and `directory:read`.

### Step 2: Read the logs

Open `http://trailguard-nhi.lab:8080/logs`, or use the terminal:

```bash
curl -s http://trailguard-nhi.lab:8080/api/logs
```

Find the line that begins `Authorization: Bearer`. Copy the token that follows.

### Step 3: Confirm the API rejects anonymous access

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  http://trailguard-nhi.lab:8080/api/internal/audit
```

The API returns `401`. It needs a bearer token.

### Step 4: Use the leaked token

```bash
curl -s -H 'Authorization: Bearer ocr-svc-trailguard-7c1e4a9b' \
  http://trailguard-nhi.lab:8080/api/internal/audit
```

The response contains the Trailline audit exceptions and the export marker, which
is the flag. Copy the `OCR{...}` value into the exercise flag box.

## What Just Happened?

You used a credential that was never meant to leave the workload. The application
did not distinguish a token used by the TrailGuard worker from a token used by a
learner with `curl`. The token's scopes allowed an export even though the task
only needed read access.

This is a **non-human identity** incident. The missing controls are:

- secret redaction in logs;
- **audience restriction**, so only the intended API accepts the token;
- **workload binding**, so the API can tell the TrailGuard worker from any
  other client presenting the same string;
- least-privilege scopes;
- short lifetimes and automatic rotation;
- alerting on unexpected token use.

Audience restriction and workload binding are not the same control. An
audience-restricted token is still a bearer token: anyone who steals it can
replay it to that audience. Workload identity, mTLS, or a proof-of-possession
token such as DPoP binds the credential to the client that should use it.

## What Should Happen After Discovery?

Finding the token is the start of an incident, not the end. Use this lifecycle:

| Step | Action | Why |
|---|---|---|
| 1 | **Preserve evidence and contain the exposure** | Snapshot the log line, the access records, and the token metadata; stop the leak before it grows |
| 2 | **Revoke the token** | Stops the current credential from working, including any copy an attacker holds |
| 3 | **Determine what was accessed** | Establishes scope, affected records, and whether the token was replayed |
| 4 | **Issue a least-privilege replacement** | Restores the worker with only the scopes it needs |
| 5 | **Restore service and rotate automatically** | Removes the long-lived secret and prevents recurrence |
| 6 | **Fix the design** | Add log redaction, workload authentication, and credential lifecycle controls |
| 7 | **Verify the old token fails** | Proves the revocation and the replacement took effect |

Containment and evidence preservation come first; revocation is immediate after
that. Replacement and rotation recover the service. Log review, redaction, and
workload binding prevent a repeat. Do not skip straight to “change the password”
and leave the old token valid, and do not delete the logs you need as evidence.

## Concept Check

??? question "What should happen first after a leaked service token is discovered?"
    A. Wait for it to expire.  
    B. Revoke the token.  
    C. Reduce the scopes only.  
    D. Delete the logs.

    **Correct answer: B.** Revoke first to stop the credential working. Then
    review the logs, issue a least-privilege replacement, rotate automatically,
    and reduce scopes. Deleting the logs destroys evidence.

## Defensive Controls

- **Redact at the logging layer.** Strip `Authorization`, cookies, and
  token-shaped values before they reach disk or a log aggregator.
- **Restrict the audience.** Set the token's audience to the audit API so no
  other service accepts it.
- **Bind the token to the workload.** Use workload identity, mTLS, or a
  proof-of-possession token so a copied string is not enough. Audience
  restriction alone does not stop replay to the intended API.
- **Scope the identity.** Grant only the API and action the worker needs. Do not
  reuse a broad deployment token for a read-only review.
- **Keep lifetimes short.** Issue a token per task and rotate on a schedule.
- **Alert on anomalies.** A token used from a new workload, a new network, or
  outside the scheduled export window is suspicious.
- **Rotate on exposure.** Treat a leaked token as a credential incident: preserve
  evidence, revoke, reissue, and review the audit log.
- **Verify the fix.** Confirm the old token returns `401` and the replacement
  works only from the intended workload.

## Review Questions

1. Which log line leaked the credential, and what should the logger have written
   instead?
2. The API returned `401` without a token. Why is that not enough protection?
3. Which scope removal would have prevented the export?
4. What evidence would prove whether the token was used by TrailGuard or by an
   attacker?
5. What is the difference between an audience-restricted token and a
   sender-constrained token?
6. How would you prove that the leaked token no longer works after remediation?
