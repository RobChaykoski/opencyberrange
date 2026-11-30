# Submitting Flags

Submitting the correct flag is how you complete a lab. The Submit Flag form sits in the Active Lab panel. A correct answer marks the lab complete and tears the environment down, so submit only when you are ready to finish.

## Prerequisites

- A running lab and a flag you have recovered. See [Working Inside a Lab](06_Working_Inside_a_Lab.md).

## Submit a flag

1. In the Active Lab panel, find the **Submit Flag** form. The input shows the placeholder `OCR{your_flag_here}`.
2. Paste your flag exactly as you found it.
3. Click **Submit**, or press Enter. While the platform checks, the button reads "Checking...".
4. Read the result message below the form.

<figure markdown>

![The Submit Flag form inside the Active Lab panel, with the OCR flag input and Submit button](img/submit-flag.png)

<figcaption>The Submit Flag form sits in the right-hand column of the Active Lab panel, beside the connection details and workbook callout.</figcaption>
</figure>

**What you should see:** a green success message on a correct flag, then the panel closes itself after a couple of seconds as the environment is torn down. A wrong flag shows a red message and the lab keeps running.

## Submit from RangeBox

When the exercise is running in RangeBox, you do not need to return to the
Active Lab panel to submit the flag. The lab dock at the bottom of the RangeBox
window shows the target IPs and a **Flag** field. Paste the flag there and click
**Submit flag**. The same format, case, rate-limit, and teardown rules apply.

The RangeBox makes the copy step short:

- Copying an `OCR{...}` value inside the desktop fills the flag field
  automatically. Check the value and submit.
- If the guest clipboard does not propagate, click **Paste** to read the browser
  clipboard, or press Ctrl+V in the field.
- Pasting a whole log line or shell prompt keeps only the first `OCR{...}`
  value, so the wrapper around the flag does not cause a rejection.
- The **Clipboard** panel has **Read clipboard** and **Use as flag** for text
  already in the RangeBox clipboard.

!!! warning "Text only"
    Files cannot leave or enter the RangeBox. File drops and file pastes are
    rejected. Copy the flag as text, not as a file attachment.

## Flag format and matching rules

The platform matches flags exactly. Keep these rules in mind.

| Rule | Detail |
|------|--------|
| Format | A flag looks like `OCR{...}` where the inside is lowercase letters, digits, and underscores |
| Case | Matching is case-sensitive; type the flag exactly as found |
| Whitespace | Leading and trailing spaces are trimmed for you |
| Rate limit | About 10 submissions per minute per lab |
| Cooldown message | "Too many attempts. Please wait 60 seconds." when you submit too fast |
| Already complete | Resubmitting a finished lab returns "You have already completed this lab#" |

## What a correct flag does

The diagram below highlights the transition a correct flag triggers.

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> Checking: Submit flag
    Checking --> Running: wrong flag
    Checking --> Completed: correct flag
    Completed --> [*]: environment torn down
```

## Read these before you submit

!!! warning "A correct flag destroys your environment"
    Submitting the correct flag auto-stops the lab and tears the environment down. You lose any shell, files, or notes left inside the lab. Save anything you need before you submit.

!!! note "Stopping is not completing"
    Only a correct flag marks a lab complete and unlocks the next one. Stopping a lab ends the session without credit. See [Stopping a Lab](10_Stopping_a_Lab.md).

If a flag you believe is correct is rejected, check the format and case first, then use **Request human review** in the flag form. A refused correct flag is a defect, not a learner error: the review request keeps the attempt evidence so an operator can check the stored answer. If you also need to keep working, send **Stuck? Ask for help** from the same panel. See [Getting Help When You Are Stuck](34_Getting_Help_When_Stuck.md). For the full rules, see [Flag Format and Submission Rules](../06_Lab_Workflow_Reference/03_Flag_Format_and_Submission_Rules.md).
