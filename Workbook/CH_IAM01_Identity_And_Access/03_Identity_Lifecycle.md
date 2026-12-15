# Identity Lifecycle: Joiners, Movers, and Leavers

## Before You Begin

- [ ] You have completed **OAuth and OpenID Connect**
- [ ] You have the exercise panel open
- [ ] You can open the directory and test an API token
- [ ] You will use only the fictional accounts in this lab
- [ ] You will not test a real token or account

!!! note "Access does not expire by itself"
    An account that is no longer needed still works until someone disables it.
    Tokens are often forgotten because they do not look like user accounts.

## Scenario

A community centre is overdue for its quarterly access review. The volunteer
coordinator left 14 months ago. The account was never disabled, and the API
token was never revoked.

The directory shows current accounts, roles, departments, last login dates,
tokens, and scopes. Your job is to find the leaver who should have been removed,
find the mover who kept old access, test the token, recover the training token,
and write the offboarding and mover fixes.

## Background

Identity lifecycle work is usually described as **joiner, mover, leaver**:

| Stage | What should happen |
|---|---|
| **Joiner** | Create the account, assign the minimum role, enroll MFA, and record an owner. |
| **Mover** | Remove old access, grant new access, and review shared resources. |
| **Leaver** | Disable the account, revoke tokens and sessions, transfer ownership, and record the review. |

Two related ideas matter here:

- **Least privilege:** an account should have the access its current job needs,
  not every permission it has collected.
- **Access review:** a scheduled check that every account, role, token, and
  service identity still has a current owner and a reason to exist.

Service accounts are easy to forget because no person signs in to them. Give
each one a named owner, a documented purpose, a minimal scope, and a rotation
plan.

**Disabling is not revocation.** Disabling an account stops interactive sign-in.
Access tokens, refresh tokens, and API keys that were already issued can keep
working until they expire or are revoked. A leaver checklist must do both, and
must confirm that the old credential is rejected afterwards.

## Walkthrough

### Step 1: Open the directory

Open:

```text
http://identity-life.lab:8080/directory
```

The table shows each account's user, role, department, move history, status,
last login, API token, and scope.

### Step 2: Find the account that should not be active

Compare `status` with `last_login`. One account is still **active** but has not
signed in for more than a year. That is a **candidate leaver**, not proof:
inactivity can also mean a volunteer on leave or a shared account nobody uses.
Confirm the departure against the authoritative roster or HR record the exercise
provides before you disable anything.

The same account has the `reports:admin` scope. A volunteer who left should not
still hold an administrator token.

### Step 3: Test a read-only token

Use the form on the access-review page, or:

```bash
curl -s 'http://identity-life.lab:8080/api/reports?token=tok_amara_staff_2b7c'
```

The endpoint returns **403**. The token has `reports:read`, but the export
requires `reports:admin`.

### Step 4: Test the stale admin token

Use the token from the leaver account:

```bash
curl -s 'http://identity-life.lab:8080/api/reports?token=tok_rowan_9f2c'
```

The export opens and contains the training token. Copy the `OCR{...}` value into
the flag box.

!!! warning "The lab accepts a token in the URL; a real client must not"
    The `?token=` form is deliberate so the exposure is visible. URLs are
    recorded in browser history, proxy and server logs, and `Referer` headers.
    A real client sends the credential in a header:

    ```bash
    curl -s -H 'Authorization: Bearer tok_rowan_9f2c' \
      http://identity-life.lab:8080/api/reports
    ```

    The header keeps the token out of the URL. Revocation is still what stops a
    leaked token from working.

### Step 5: Find the mover

Look for an account with a department change and an old scope that survived it.

`priya` moved from **Finance** to **Community Programs** on 2026-08-15. Her role
changed, but her scope still includes `finance:read`. That is a **mover**
finding: the old department's access should have been removed when the move
happened.

A mover checklist:

```text
1. Remove the old department's access.
2. Grant only the new department's access.
3. Review shared drives and distribution lists.
4. Update the account owner and the review record.
```

A role change is not an access review. The old permission persists until someone
removes it.

## Concept Check

??? question "Which account is the mover finding?"
    A. `amara`.  
    B. `rowan`.  
    C. `priya`.  
    D. `svc-reports`.

    **Correct answer: C.** `priya` moved from Finance to Community Programs but
    still has `finance:read`. `rowan` is the leaver; `amara` and `svc-reports`
    are current accounts.

### Step 6: Write the offboarding fix

Write a short checklist for the coordinator:

```text
1. Disable the account on the last working day.
2. Revoke API tokens, sessions, and refresh tokens.
3. Transfer files, mailboxes, and shared-drive ownership.
4. Remove group and application access.
5. Record the review and the date.
```

### Step 7: Record the access-review evidence

A review that leaves no record cannot be audited. Record one row per decision:

| Field | Example |
|---|---|
| Account | `rowan` |
| Permission or scope | `reports:admin` |
| Owner | Volunteer coordinator |
| Decision | Remove |
| Date | 2026-12-15 |
| Evidence | Directory row and the token test result |
| Remediation | Account disabled, token revoked, ticket closed |

## Prove the Fix

- the leaver cannot sign in;
- the old administrator token returns `401`;
- `priya` no longer has `finance:read`;
- a current account's token still works;
- the review row names the owner, decision, and date.

## What Just Happened?

- The account was never disabled, so it remained a valid identity.
- The token was never revoked, so it still worked without a person signing in.
- The account held more access than the role needed.
- The quarterly review did not catch the gap.
- The 403 versus 200 response showed the difference between read and admin
  scope.
## The Fixes

| Problem | Fix |
|---|---|
| Leaver account remains active | Trigger offboarding from the HR or roster event, not from a reminder |
| Token still valid | Revoke all credentials and sessions as part of offboarding |
| Excess privilege | Assign the minimum scope and review it when the role changes |
| Shared credentials | Give each service a named owner and a unique credential |
| Review missed the gap | Run scheduled access reviews with a named reviewer and evidence |
| No record | Keep the review date, decision, and owner for audit |

## Analysis Questions

**1. Why is a disabled account not enough if its API token still works?**

**2. What is the difference between a user account and a service account?**

**3. Which account is the leaver, and what evidence supports that?**

**4. Which account is the mover, and which scope should have been removed?**

**5. Why did the read-only token return 403 instead of 200?**

**6. What should happen to a leaver's files and shared drives?**

**7. How would you prove that an access review actually happened?**

**8. What would you check first if a former employee's token appeared in a log?**

## Accessibility

- The directory is a table. Read one column at a time if it is wide.
- The token can be copied from the table or tested with the form; a terminal is
  optional.
- All commands are plain text and work with a keyboard.
- If the table is difficult to read with a screen reader, ask for the directory
  as a list of accounts with one field per line.
