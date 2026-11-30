# Getting Help When You Are Stuck

Every running exercise has a **Stuck? Ask for help** control. Use it when the
workbook, the terminal, or the platform does not behave the way the instructions
say. It creates a support ticket for a person and lets you keep working while you
wait.

Asking for help is never graded. It does not lower your score, remove a
completion, or count against you in a course.

## Prerequisites

- A running lab. See [Launching a Lab](04_Launching_a_Lab.md).
- The Active Lab panel open on the track page. See
  [Working Inside a Lab](06_Working_Inside_a_Lab.md).

## Open the help form

1. In the Active Lab panel, scroll below **Submit the flag**.
2. Click **Stuck? Ask for help**. The form expands in place.
3. Fill in the fields:
   - **Where are you stuck?** A short location, such as `step 3, opening the flag
     file`, or the tab you are in.
   - **What happened?** What you tried and what you saw. This is the message a
     person reads, so include the command and the error text. At least ten
     characters are required before the send button enables.
   - **Contact email (optional).** Leave it empty to be contacted through your
     platform account, or add an address if you would rather be reached there.
4. Click **Send to support**.

<figure markdown>

![The Stuck? Ask for help form with a step, a description of the problem, and an optional contact email](img/stuck-help.png)

<figcaption>The help form stays inside the Active Lab panel. Your lab keeps running while the ticket is worked.</figcaption>
</figure>

**What you should see:** a message such as `Support ticket SUP-000123 created. A
person has been notified.` Your session and your work stay exactly as they were.

## What happens next

- The request appears in the operator's **Admin → Support** queue with your
  learner name, the lab, the journey stage, and the step you named.
- An operator claims the ticket and works it. When it is resolved, the ticket
  keeps a short resolution note.
- Email notification is best effort. The queue is the durable record, so the
  ticket is not lost if mail is delayed.
- You do not have to wait in the form. Keep reading, keep trying, and submit the
  flag when you find it.

## What not to paste

!!! warning "Never paste a live flag"
    The form is for the problem, not the answer. A pasted `OCR{...}` value is
    redacted before the ticket is stored, but leave it out anyway. Describe where
    the flag should be and what you see instead.

Do not paste passwords, API tokens, VPN private keys, or other people's personal
data. The message is visible to platform administrators.

## Choose the right control

The Active Lab panel has three ways to ask for something. They go to different
places.

| Control | Use it when | What it creates |
|---|---|---|
| **Stuck? Ask for help** | You do not understand a step, a command fails, or you cannot find something | A support journey ticket (`SUP-...`) for a person |
| **Report an issue** | The lab itself is broken: a target is down, the workbook is wrong, or an image is missing | A lab issue for triage |
| **Request human review** | You are confident your flag is correct but the platform rejects it | A review request attached to that lab attempt |

A refused correct flag is a platform defect. Report it with **Request human
review** and mention it in a Stuck ticket if you also need to keep moving.

## Related pages

- [Working Inside a Lab](06_Working_Inside_a_Lab.md)
- [Submitting Flags](07_Submitting_Flags.md)
- [Flag Not Accepted](../07_Troubleshooting/06_Flag_Not_Accepted.md)
- [Privacy, Consent, and Your Data](18_Privacy_And_Your_Data.md)
