# Beginner help coverage

A first lab fails for reasons that have nothing to do with security. This page
defines the help every beginner must receive **before their first lab**, where
it appears, and how we know it is covered. The learner-facing answers live in
[`LEARNER-COURSE-GUIDE.md`](LEARNER-COURSE-GUIDE.md#before-your-first-lab) and in
the lab workspace; this page is the coverage contract.

## Definition of done

A learner who has never used a cyber range can, without asking anyone:

1. open the environment;
2. find a terminal;
3. know which machine they are typing on;
4. resolve a lab hostname;
5. recognise a flag;
6. submit it and see the result.

If any of the six needs a question, the help is not finished.

## The six questions

| # | Learner question | The answer must say | Appears in |
|---|---|---|---|
| 1 | **Where is the terminal?** | The lab runs in a browser desktop. Open the **Desktop** tab in the exercise workspace; the terminal is the terminal application in that desktop. Nothing is installed on the learner's own computer. | Workspace empty state, learner guide, briefing |
| 2 | **Which machine do I use?** | The browser desktop, not the learner's laptop. It is already on the lab network, so lab hostnames resolve there and nowhere else. | Workspace empty state, access diagram, learner guide |
| 3 | **Where do commands go?** | Into the terminal **inside the desktop** (or the target's shell after connecting). The course page, workbook, and notes fields are not a shell. | Learner guide, briefing |
| 4 | **Where do hostnames come from?** | The briefing lists the target hostnames for this lab. Use those names (or the addresses in the lab notes); they resolve only inside the lab. Do not invent names or use internet addresses. | Briefing hostname list, lab notes, learner guide |
| 5 | **What does a flag look like?** | `OCR{...}` — a short token with underscores, for example `OCR{example_token}`. It appears in a file, command output, or service response. Case and braces matter. | Briefing, flag panel, learner guide |
| 6 | **Where do I submit it?** | The **Flag** section of the exercise page (the Flag button in the workspace tabs). Paste the whole `OCR{...}` value, submit, and read the result. A failed attempt explains why rather than only saying "wrong". | Flag panel, workspace tabs, learner guide |

## Wording rules

- Say **desktop** and **terminal**, not "console", "shell", "VM", or "box".
- Never assume the learner's operating system; the desktop is in the browser.
- Never assume a hostname, IP, or credential is known; point to where it is
  listed for this lab.
- Show one full example flag; never show a real flag from a live lab.
- Say what a correct and an incorrect submission each look like.
- Keep each answer to a short paragraph plus one concrete step.

## Placement

| Surface | What it carries |
|---|---|
| Exercise workspace, before launch | Questions 1–3 as a short "First time here?" panel with a link to the guide |
| Briefing tab | Questions 4–6, next to the hostname list and flag instructions |
| Flag panel | The expected format and what each result means |
| Learner guide | All six, with the worked example |
| Course page | A link to the guide, not the whole text |

## Automated coverage

`python scripts/check-beginner-help.py` asserts the learner guide contains all
six headings, each with a substantive answer and its key term. CI runs it with
the other content gates. It cannot judge whether the wording is *clear*; that is
the review question below.

## Review questions

Ask a person who has never seen the platform:

1. Where would you type a command?
2. Which computer are you controlling?
3. How would you find the machine name?
4. What are you looking for, and what does it look like?
5. Where would you put it?

Record the answers with the release. Any hesitation is a help defect, not a
learner defect.
