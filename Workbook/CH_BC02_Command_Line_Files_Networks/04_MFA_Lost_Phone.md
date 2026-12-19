# Exercise 2.4: MFA and the Lost Phone

## Before You Begin

- [ ] You have the exercise panel open
- [ ] You can open the staff portal and the staff directory
- The staff portal answers on `mfa.lab` inside the lab network.
- [ ] You know you can use hints at any time
- [ ] You will use only the fictional demo account
- [ ] You will not enter a real password, recovery answer, or authenticator code
- [ ] The demo account and password exist only in this isolated lab; never reuse
  them outside the exercise

!!! note "Recovery is part of MFA"
    A second factor only helps if the recovery path is at least as strong as the
    factor it replaces. A security question that anyone can answer from a public
    profile turns MFA into a formality.

## Scenario

A community centre volunteer lost their phone on the way to the Tuesday
reading circle. The staff account uses a password and an authenticator app. The
volunteer needs to get back in today.

The portal offers a recovery question. Your job is to follow the recovery path,
recover the training token, and explain why the second factor did not protect
the account.

## Background

| Method | Phishing resistance | Main weakness |
|---|---|---|
| SMS code | Low: a code can be relayed or intercepted | SIM swap, interception, number recycling |
| Authenticator app (TOTP) | Medium: a real-time phishing page can relay the code | Phone loss, backup and recovery |
| Hardware key / passkey | High when bound to the site's origin | Device loss, enrollment and recovery |

There is no single ranking that holds everywhere, so compare four things rather
than memorising an order:

| Property | Question to ask |
|---|---|
| Phishing resistance | Can the factor be replayed to a lookalike site? |
| Recovery risk | If the factor is lost, what does it take to get back in? |
| Deployment cost | Can the organisation hand it out and support it? |
| Availability | What happens when the device is lost, replaced, or out of battery? |

TOTP is a real improvement over SMS, but it is not phishing-proof: a live attacker
can ask for the code and use it immediately. Passkeys reduce that risk; they also
differ in whether they are bound to one device or synchronised across several,
which changes the recovery story.

The order matters: a strong factor with a weak recovery question is only as
strong as the question. A recovery answer that is public, guessable, or stable
for life is a password reset waiting to happen.

## Walkthrough

### Step 1: Sign in with the demo account

Open the exercise page and choose **Open the staff sign-in**. Use:

```text
amara / Library2026!
```

The password is accepted. The portal then asks for a six-digit authenticator
code.

### Step 2: Notice the block

The volunteer's phone is lost, so there is no code to enter. The page offers
**Use account recovery**. That is the path an attacker would also try.

### Step 3: Read the recovery question

Open the recovery form. It asks for the account username and a favourite book.
The answer is not a secret if the organisation publishes staff profiles.

### Step 4: Check the public staff directory

Open the staff directory and read Amara's profile. The favourite book is listed
there. This is the same information a stranger could find.

### Step 5: Recover the account

Submit the username and the book title. The recovery flow resets MFA and shows
the training token. Copy the `OCR{...}` value into the flag box.

### Step 6: Compare the recovery options

Now that recovery succeeded, compare the path you used with the alternatives:

| Recovery option | Strength | Why |
|---|---|---|
| Security question | Weak | The answer may be public, guessable, or stable for life. It is often weaker than the password it resets. |
| Recovery codes | Stronger | Pre-generated, single-use, and usable offline. They do not depend on a public profile or a phone number. |
| Secondary authenticator | Stronger | A second enrolled app or device keeps a possession factor when the first device is lost. |
| Hardware security key / passkey | Phishing-resistant when correctly implemented | It is bound to the site's origin and requires physical possession, so a lookalike site cannot replay it; security still depends on implementation, recovery design, and account configuration. |

Treat this as emphasis on **phishing resistance**, not a universal ranking of
methods. FIDO2/WebAuthn passkeys and hardware security keys are appropriate
examples of phishing-resistant authentication when properly implemented, but no
single factor is automatically secure in every deployment.

The comparison is not a licence to skip recovery design. The strongest setup
combines a phishing-resistant primary factor, a second enrolled authenticator,
and recovery codes stored offline. A security question should not be the only
way back in.

### Step 7: Write the lost-phone plan

Write the order the centre should follow when a volunteer loses a phone. For a
lost device where compromise is not suspected:

1. Verify the account owner's identity through an approved process.
2. Decide whether the lost device may have been compromised: was it unlocked, and
   did it leave your possession?
3. Revoke the lost authenticator so it can no longer be used for this account.
4. Review and revoke potentially compromised sessions.
5. Enroll a replacement authenticator using a pre-generated recovery code or a
   second enrolled device.
6. Notify the account owner and the coordinator.
7. Review authentication logs and document the recovery event, including who
   approved it, what was revoked, and what was enrolled.

For **suspected compromise**, containment moves to the front: revoke sessions and
remove the lost authenticator first, notify the account owner, then recover
access. Ordinary recovery can wait a few minutes; an active attacker cannot.

## What Just Happened?

- The account had a strong second factor, but the recovery path bypassed it.
- The recovery answer was published on a public profile.
- MFA protects a sign-in event; recovery protects the account when the factor is
  unavailable. Both need design.
- A security question is not a secret when the answer is part of a public bio.

## The Fixes

| Problem | Fix |
|---|---|
| Public recovery answer | Use pre-generated recovery codes or a second enrolled authenticator |
| Codes stored in the same account | Store recovery codes as sensitive credentials: offline or in a password manager, separate from the primary device. Never as screenshots or unsecured cloud notes, and replace them after use. |
| Recovery bypasses MFA | Require a second channel or an administrator-approved reset |
| No alert after recovery | Notify the account owner and revoke old sessions |
| No recovery plan | Document the lost-phone steps before an incident |

## Analysis Questions

**1. Why is a public favourite book a weak recovery answer?**

**2. Which MFA method would you recommend for a volunteer account, and why?**

**3. What should happen to old sessions after a recovery?**

**4. Why is MFA not “set and forget”?**

**5. What would you check in the sign-in logs after a recovery event?**

**6. How could the centre test its recovery plan without exposing a real
account?**

## Accessibility

- The portal and directory are text pages. You can complete the exercise with a
  keyboard.
- The recovery form accepts copy and paste; use the exact book title from the
  profile.
- If the sign-in form is difficult to use, ask your instructor for the recovery
  path directly.
- Never use a real authenticator code or personal recovery answer in a lab.
