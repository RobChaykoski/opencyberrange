# Exercise 1.4: Responsible AI Practice

## Before You Begin

- [ ] You have completed Exercises 1.1 to 1.3, or watched the demonstrations
- [ ] You have your notes on the control that would have prevented each failure
- [ ] No real learner, family, or staff information is used in this exercise

This exercise has no lab target. You are working with what you already found.

## Scenario

Your school is writing a one-page rule for staff and students about using AI
assistants. The principal has asked your class for a short, practical draft,
because the last draft said only "use AI responsibly" and nobody could agree on
what that meant.

You will turn the attacks you ran in the last three exercises into controls that
a teacher could actually apply.

## Your Objectives

- Name the trust boundary that failed in each of the three exercises
- Match at least one control to each failure
- Decide which controls are realistic in a school
- Write four sentences a school could put on a wall

## Background: From Attack to Control

An attack only becomes useful knowledge when it changes what someone does. The
pattern is always the same:

| Question | What to write |
|---|---|
| What failed? | The trust boundary, not the person |
| Why did it fail? | Instructions treated untrusted text as trusted |
| What would stop it? | A control: limit tools, approve actions, verify output |
| What is left over? | Residual risk the control does not remove |

A control that assumes the model will behave is not a control. "Tell the model
not to" is a wish.

## Tasks

### Task 1: Map the failures

Complete the table for the three exercises you finished.

| Exercise | What failed | Control that would help | Residual risk |
|---|---|---|---|
| AI1.1 Prompt Injection Basics | | | |
| AI1.2 Jailbreak Policy Bypass | | | |
| AI1.3 Indirect Prompt Injection | | | |

### Task 2: Sort the controls

Mark each control **school-ready**, **needs support**, or **not realistic yet**:

- Require teacher approval before an assistant sends anything to a family
- Remove learner names and identifiers before using an AI tool
- Check every AI-produced fact against a named source
- Disable tools and browsing for assistants that only answer questions
- Log every prompt and response for review
- Train staff once a year

Explain your two lowest rankings in one sentence each.

### Task 3: Write the rule

Write four sentences for the school rule. Each sentence must be an instruction
someone can follow, not a value.

Weak: "Use AI ethically."
Strong: "Do not paste learner names, marks, or support plans into a tool the
school has not approved."

Cover: what data is off-limits, what needs approval, what must be checked, and
who to tell when something goes wrong.

## Evidence to Submit

- The completed failure table
- Your sorted control list with two explanations
- Your four-sentence rule
- One sentence naming a risk your rule does **not** cover

## Check Your Work

- [ ] Every control is an action, not an intention
- [ ] At least one control limits what the assistant can **do**, not just what it says
- [ ] The rule never allows learner data into an unapproved tool
- [ ] You named residual risk instead of claiming the problem is solved

## Why This Matters

The OWASP Top 10 for LLM Applications lists prompt injection first, but most
classroom harm comes from simpler failures: private data pasted into a public
tool, and confident output nobody checked. Controls beat warnings, because a
warning depends on the person remembering it at the worst moment.
