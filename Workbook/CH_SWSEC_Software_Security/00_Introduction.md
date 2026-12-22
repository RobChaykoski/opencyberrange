# SWSEC01: Software Security Foundations

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `SWSEC01` — Software Security Foundations
    **Prerequisites:** `WEB02` — SQL Injection and Web Exploitation
    **Recommended next:** `SWSEC02` — API Testing with Karate
<!-- END GENERATED CHAPTER POSITION -->

## What this course is

Software security is the practice of reading, testing, and fixing software so
that it does what its users expect and nothing more. This course starts with
reading code and noticing missing checks, then moves into injection bugs,
access-control mistakes, and eventually writing an exploit against a safe,
local target.

You do **not** need to be an experienced programmer to start. If you can read a
short page, follow a link, and explain what you observed, you can begin.

## The five-level path

| Level | Theme | What you will do |
|---|---|---|
| 1 | Reading Code for Bugs | Inspect shipped JavaScript and find a hidden route |
| 2 | Injection and Exploitation | Turn untrusted input into an extra command |
| 3 | Authentication and Authorization | Find broken access-control checks |
| 4 | Memory Safety and Exploit Development | Triage a crash and write a first exploit script |
| 5 | Capstone Exploit Development | Build and document an end-to-end exploit |

Levels 1 and 2 are browser-only and are the DevFest starter pair. Levels 4 and
5 will use a RangeBox or terminal; they are not required for the DevFest
competition.

## Safety and ethics

- Every target in this course is fictional. There is no real attendee, speaker,
  customer, or production system in the lab.
- The lab containers are isolated. You cannot reach the public internet from a
  target, and the platform drops container capabilities.
- The command-injection exercise deliberately runs a shell inside its own
  container. That is the bug you are learning to find, not permission to attack
  anything outside the lab.
- Never test a system you do not own or have written permission to test.
- If you find a real secret outside the lab, stop and tell a facilitator.

## How to work

1. **Read** the scenario and objectives.
2. **Observe** the page, the source, or the response.
3. **Try** one small change at a time.
4. **Record** what you sent and what came back.
5. **Explain** the bug and the fix in your own words.

Using hints is allowed. The first hint is a starting point, not a penalty.

## Start here

- [Hidden Export Route](01_Hidden_Export_Route.md)
- [Diagnostics Command Injection](02_Diagnostics_Command_Injection.md)
- [Chapter Review](03_Chapter_Review.md)

## Further Reading

Optional, and none of it is assessed. These explain the models the exercises
only exercise.

- The Missing Manual, [SQL Injection & XSS, Explained](https://themissingmanual.dev/guides/sql-injection-and-xss) — one root cause, one cure: keep data as data. Read it before `02_Diagnostics_Command_Injection.md` if the injection still looks like a trick rather than a category.
- The Missing Manual, [Supply-Chain Security](https://themissingmanual.dev/guides/supply-chain-security) — lockfiles, typosquatting, and trusting code you did not write.
- The Missing Manual, [OWASP Top 10, Explained](https://themissingmanual.dev/guides/owasp-top-10) — a shared vocabulary for the findings you report.
- Quizbun, [Copyright & licenses for people who ship code](https://quizbun.fyi/quizzes/copyright-and-licenses-for-people-who-ship-code/) — fifty-one questions on MIT's one condition, Apache-2.0's patent grant, when AGPL §13 actually triggers, and why "no licence" means all rights reserved. It is the same rule set this platform ships under, and the reason some tools here stay reference-only.

The full register, including the licence position for each source, is
[Free training and certifications](../FREE-TRAINING-AND-CERTIFICATIONS.md).

