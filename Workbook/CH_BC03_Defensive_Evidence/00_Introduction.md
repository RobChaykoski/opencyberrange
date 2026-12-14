# BEG03: Defensive Evidence

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `BEG03` — Defensive Evidence
    **Prerequisites:** `BEG02` — Command Line, Files, and Networks
    **Recommended next:** `BEG04` — Applied Challenges
<!-- END GENERATED CHAPTER POSITION -->

## Welcome

In Stage 1 you learned to move around the RangeBox desktop and find files. In
Stage 2 you looked at how names, addresses, commands, and web responses fit
together. In Stage 3 you switch to the defender's side: reading the records a
service leaves behind and explaining what happened.

You do not need to install anything. The activity works in RangeBox or the lab
browser, and hints are always allowed.

## What You Need

- A browser
- The exercise panel open in SWOCTS Cyber Range
- A RangeBox desktop, or the lab browser as a fallback

## Three Ideas to Carry Forward

### 1. A log is evidence

Servers write down what they saw: who connected, what they asked for, and how the
server answered. A log is not the whole story, but it is often the first useful
record.

### 2. Status codes tell you what happened

A **200** response means the server handled the HTTP request successfully. It
does not, on its own, prove that a login worked, that the reader was authorised,
or that the action behind the request completed. A **404** means the server could
not find the requested page.

Repeated 404s from one address can suggest someone is guessing at paths, but the
reading depends on what was requested, who asked, when, and what the application
normally does. A run of failures ending in a 200 is a reason to investigate, not
a conclusion.

### 3. Patterns matter more than single lines

One failed request is usually noise. A burst of failures from one source,
followed by an unusual successful response, is a pattern worth explaining.

## Activities

1. [Exercise 3.1 -- Log Detective](01_Log_Detective.md) — read a short access log,
   separate normal traffic from probing, and recover the training token.
2. [Exercise 3.2 -- Media Provenance](02_Media_Provenance.md) — compare two images
   using source, provenance, metadata, and independent corroboration, then state
   what the evidence does not prove.
3. [Chapter Review](03_Chapter_Review.md) — consolidate the defensive loop.

## How to Work Safely

- The service and the log are fictional.
- You are reading evidence, not attacking a real system.
- Do not paste real names, real addresses, or personal information into your
  answers.
- If something looks like a real secret outside this exercise, stop and tell your
  instructor.

## The Defensive Loop

1. **Read** the record carefully.
2. **Separate** normal activity from unusual activity.
3. **Explain** what the evidence supports and what it does not.
4. **Recommend** a small, responsible next step.
