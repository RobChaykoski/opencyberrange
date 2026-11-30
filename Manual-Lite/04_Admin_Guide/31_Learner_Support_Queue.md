# Learner Support Queue

Learners can ask for help from inside a running exercise with **Stuck? Ask for
help**. Each request becomes a support journey ticket in **Admin → Platform
settings → Support**. The queue is the durable record of that request; the email
notification is only a prompt to look at it.

Support is a **journey ticket** type, not a separate mailbox. It shares the
identity and lifecycle contract used by the campaign tickets: a readable key
such as `SUP-000123`, a priority, `open → claimed → resolved`, an assignee, and a
resolution note. See `docs/JOURNEY-TICKETS.md` in the repository.

## Prerequisites

- An account with the admin role.
- A learner has sent at least one request, or you are testing with a test
  account.

## Open the queue

1. Sign in as an administrator.
2. Open **Admin → Platform settings** (`/admin?tab=settings`).
3. Select the **Support** category.
4. Choose a status filter: **Open**, **Claimed**, **Resolved**, or **All**.

The queue shows one card per ticket with the ticket key, priority, status, and
creation time. Under that it shows the learner, the lab, the journey stage, the
step the learner named, the message, the contact address, and any assignee or
resolution note.

<figure markdown>

![The Learner support queue showing an open ticket with the learner, lab, step, message, Claim button, and resolution note field](img/admin-support-queue.png)

<figcaption>Admin → Platform settings → Support. Claim a ticket before working it, then resolve it with a short note.</figcaption>
</figure>

## Work a ticket

1. Read the step and the message. If the learner named a lab step, open that lab's
   workbook so you are looking at the same instruction.
2. Click **Claim** so other administrators can see who owns it. The ticket moves
   to `claimed` and shows your name.
3. Help the learner through their contact address or their platform account.
4. Enter a short **Resolution note** describing what was wrong and what fixed it.
5. Click **Resolve**. The ticket moves to `resolved` and records the time.

A resolution note is optional, but write one. It is the only record of why the
ticket closed, and it is what turns a support queue into evidence for the next
onboarding fix.

!!! note "Claim conflicts return 409"
    If another administrator already holds the ticket, **Claim** returns a
    conflict and names the holder. The same administrator can re-claim a ticket
    they already own. Resolved tickets cannot be claimed again.

## What the learner sees

The learner gets a ticket key and the message that a person has been notified.
Their lab keeps running; the form does not block them. Asking for help never
changes a grade, a completion, or a course result.

## Privacy and redaction

- A pasted `OCR{...}` flag is redacted before the ticket is stored. The regex is
  bounded so a long paste cannot stall the request.
- The ticket carries the learner, the lab slug, the session context, the journey
  stage, and the optional contact address. Administrators of the same
  institution can read it.
- Do not copy ticket text into a public issue or a release note without removing
  names and contact details.

## Triage routine during a pilot

- Check **Open** at the start and end of each support day.
- Claim before working, even when you are the only operator; the timestamps show
  response time.
- If the request is a broken lab rather than a stuck learner, record it as a lab
  issue as well so content triage sees it.
- Resolve with the words that would have prevented the ticket. Those notes are
  the input to the workbook and onboarding fixes.
- Watch the daily count. A rising queue with the same step named is a content
  defect, not a support load problem.

## Related pages

- [Admin Panel Overview](01_Admin_Panel_Overview.md)
- [Platform Settings](20_Platform_Settings.md)
- [Reporting and Analytics](28_Reporting_And_Analytics.md)
- [Getting Help When You Are Stuck](../02_Student_Guide/34_Getting_Help_When_Stuck.md)
