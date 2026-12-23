# IAM01: Identity and Access Foundations

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `IAM01` — Identity and Access Foundations
    **Prerequisites:** `NET00` — Network Foundations
    **Recommended next:** `IAM02` — Active Directory and Kerberos
<!-- END GENERATED CHAPTER POSITION -->

## What this course is

Identity is the control plane for almost everything else. If an attacker can
become another user, borrow a session, or reuse a leaver's token, the rest of
the security stack may never see a break-in.

This short course covers six parts of identity and access management:

| Lab | Theme | What you will do |
|---|---|---|
| 1 | Secure authentication | Decode a session cookie, forge an admin session, and explain the fixes |
| 2 | OAuth and OpenID Connect | Send an authorization code to the wrong callback and read a victim profile |
| 3 | Identity lifecycle | Review a directory, find a leaver's active token, and write the offboarding fix |
| 4 | Non-human identity | Find a leaked service token in debug logs, replay it, and redesign the workload's credentials |
| 5 | Cloud managed identity | Use an instance metadata token, read a Key Vault secret, and escalate through Azure Run Command |
| 6 | Entra apps, secrets, and PIM | Abuse a leaked helpdesk password, add app secrets, grant Global Administrator outside PIM, and write the detections |

You do **not** need prior identity experience. You do need to be comfortable
opening a browser's developer tools or running a short `curl` command. Each lab
offers both paths.

## Why this matters

- **For defenders:** session theft, token replay, and dormant accounts are
  common and quiet. They often look like a valid user doing valid things.
- **For builders:** authentication is not one checkbox. It is password storage,
  session handling, MFA, federation, token validation, and offboarding.
- **For everyone:** the person who leaves an organisation is still in the
  directory until someone removes them.

## What you will be able to do

By the end of IAM01 you should be able to:

- distinguish authentication, authorization, and session management;
- identify an insecure session design and explain how it can bypass authorization;
- explain what MFA does and does not protect;
- identify unsafe OAuth redirect configurations;
- explain how `state` and PKCE protect an authorization flow;
- identify invalid or untrusted identity tokens;
- recommend identity lifecycle controls for people and workloads;
- recommend fixes and describe how you would prove they work.

Each outcome maps to an activity and to evidence you record in the labs.

## The three questions to keep asking

1. **Who is making the request?** Authentication answers this.
2. **What are they allowed to do?** Authorization answers this.
3. **How long does that trust last?** Sessions, tokens, and lifecycle answer
   this.

A control that answers one question does not automatically answer the others.
A login form can authenticate a person and still hand them a session that
claims to be an administrator.

## Safety and ethics

- Every account, token, portal, and provider in this course is fictional.
- The targets are isolated. They do not call real identity providers or store
  real credentials.
- The labs are deliberately vulnerable in one taught area. That is the lesson,
  not permission to attack anything else.
- Never use a real session cookie, API token, or password in a lab.
- If you find a real secret outside the lab, stop and tell your instructor.

## Preparation (about 10 minutes)

If any of these are new, review them before starting:

- an HTTP request and response, including methods and status codes;
- cookies and the `Set-Cookie` header;
- URL query parameters and percent-encoding;
- HTTP redirects (`3xx`) and the `Location` header;
- JSON objects and arrays;
- bearer tokens and the `Authorization: Bearer` header.

The first lab shows each one in context. You do not need to memorise them
first.

## How to work

1. **Read** the scenario and the goal.
2. **Observe** the page, cookie, URL, or directory before changing anything.
3. **Change one thing** and record what you sent.
4. **Explain** the result in your own words.
5. **Name the fix** before you submit the flag.

Using hints is allowed. The first hint is a starting point, not a penalty.

## Start here

- [Secure Authentication](01_Secure_Authentication.md)
- [OAuth and OpenID Connect](02_OAuth_OIDC.md)
- [Identity Lifecycle](03_Identity_Lifecycle.md)
- [Non-Human Identity](04_NHI_Token_Leak.md)
- [Chapter Review](05_Chapter_Review.md)
