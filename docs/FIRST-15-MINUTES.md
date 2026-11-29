# First 15 minutes

A brand-new learner should register, launch exercise one, submit the first flag,
and feel successful **within 15 minutes, without instructor help**.

**Release gate:** at least **8 of 10** first-time participants with no prior
OpenCyberRange experience complete exercise one in 15 minutes or less without
intervention. If the gate fails, onboarding work outranks new features.

## Pre-arrival

The learner should not need documentation before registering. The sign-in screen
states, above the fold:

- no experience required;
- the first exercise takes about 15 minutes;
- supported browsers (Chrome, Edge, Firefox, Safari) and that nothing is
  installed;
- a link to what to know before starting, and to registration.

## Steps and targets

| # | Step | Target | Validation |
|---|---|---|---|
| 1 | Register, verify, sign in | 2 min | errors explained; password rules visible before submit; success confirmation |
| 2 | First login | 1 min | learner can answer "what next?" within 10 seconds |
| 3 | Orientation | 2 min | can say what a lab, workbook, and flag are, and how completion is earned |
| 4 | Launch first exercise | 2 min | finds catalogue → beginner pathway → launch without help |
| 5 | Find the material | 1 min | locates workbook, instructions, scenario, hints |
| 6 | First technical action | 3 min | knows where commands go, which system is used, what result to expect |
| 7 | Find the flag | 2 min | recognises `OCR{...}`, knows what to copy |
| 8 | Submit it | 1 min | finds the Flag section; understands success and failure messages |
| 9 | Completion | 1 min | sees confirmation, badge, and a recommended next activity |

Common failure modes to watch for: not recognising a flag, several plausible
flags, formatting confusion, vague workbook guidance, a verification email that
never arrives, and plain confusion about what to do after login.

## What the product must show

| Surface | Required content |
|---|---|
| Sign-in | the pre-arrival facts above |
| Dashboard, no completions yet | "Take me to my first exercise" and the time estimate |
| Exercise launch | "First time here?" panel: desktop not laptop, terminal inside it, hostnames in Briefing |
| Flag panel | the `OCR{...}` format and what each result means |
| Learner guide | the six beginner answers (`BEGINNER-HELP-COVERAGE.md`) |
| Completion | confirmation, badge, and a next step |

## Observer sheet

Record per participant: date, technical background (none/beginner/intermediate),
age group; times for registration, launch, first command, first flag, total;
whether help was needed for registration, navigation, workbook, lab access,
commands, or flag submission. Ask for confidence (1–5), confusion (1–5), and
whether they would start a second exercise.

## Pass criteria

All of: account created; first exercise located; workbook opened; first action
performed; flag found and submitted; no instructor intervention; total under 15
minutes; confidence ≥ 4/5; confusion ≤ 2/5; would continue.

## Automated coverage

`python scripts/check-onboarding.py` asserts the required sign-in facts, the
dashboard call to action, the launch help panel, and the flag format are present
in the front-end. It cannot measure time or comprehension; the observer sheet
does that.

Record the results with the release. A first-time failure is an onboarding
defect, not a learner defect.
