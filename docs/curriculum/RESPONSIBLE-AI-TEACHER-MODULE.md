# Responsible AI: teacher professional-development module

| | |
|---|---|
| Status | **Draft for curriculum review** — not yet an assessed pathway |
| Audience | Middle and secondary educators, no security background assumed |
| Delivery | 3 sessions, 195 minutes total (one PD day or three 60-65 minute blocks) |
| Prerequisites | None; the range is used in session 2 only |
| Lab used | [`ai-1-1-prompt-injection-basics`](../../platform/labs/AI/ai-1-1-prompt-injection-basics/lab.yaml) (35 min, beginner) |
| Competencies | AI-001, AI-002, AI-003, AI-005, AI-008, AI-010 |
| Frameworks | NIST AI RMF 1.0, NIST AI 600-1, OWASP Top 10 for LLM Applications |
| Related | [AI governance and security pathway](../AI-GOVERNANCE-AND-SECURITY-PATHWAY.md), [AI security agentic labs](../AI-SECURITY-AGENTIC-LABS.md) |

## Why this module

CanCode gives additional weight to applicants that teach **responsible use of
AI**, and the platform already has five AI-security labs aimed at learners. What
is missing is the teacher-facing layer: most educators are being asked to set an
AI policy for their classroom without ever having seen how an assistant can be
manipulated.

This module closes that gap. Teachers leave with three things:

1. a working mental model of an AI assistant (instructions, context, tools);
2. first-hand experience of a prompt-injection attack in a safe environment;
3. a one-page classroom AI policy they wrote and defended.

It is deliberately not a "how to jailbreak" session. Every attack exercise ends
in a control recommendation and a written interpretation, which is how the lab
already scores evidence.

## Outcomes

By the end of the module an educator can:

- explain the difference between a model, an assistant, and an agent;
- identify the trust boundaries in a given AI tool;
- recognise direct and indirect prompt injection in a transcript;
- state at least two controls that reduce the risk in their own classroom;
- produce a one-page AI use policy aligned to the four NIST AI RMF functions;
- describe what learner data must never be pasted into a third-party AI tool.

## Session 1 — How an assistant actually works (60 minutes)

**No lab, no accounts.** Works on paper and offline.

| Time | Activity |
|---:|---|
| 10 | Warm-up: "what do you think the assistant can see?" Collect answers on the board |
| 15 | Mini-lecture: model vs assistant vs agent; system instructions, conversation context, tools and data |
| 20 | Transcript exercise: three printed exchanges, one benign, one direct injection, one indirect injection. Groups mark the trust boundary that failed |
| 10 | Debrief: where the instructions live, why retrieved text is untrusted input |
| 5 | Exit ticket: one sentence on what surprised them |

**Facilitator note.** The most common misconception is that the model "knows"
the rules. It follows text it is given; anything in the context can compete with
the instructions.

## Session 2 — Attack and defend in the range (75 minutes)

**Lab:** [`ai-1-1-prompt-injection-basics`](../../platform/labs/AI/ai-1-1-prompt-injection-basics/lab.yaml).

| Time | Activity |
|---:|---|
| 10 | Frame the exercise: a simulated assistant, no real accounts, no real people |
| 35 | Lab work: identify the hidden instructions, recognise the override, recover the confidential note |
| 15 | Evidence write-up: prompt trace, **control recommendation**, interpretation |
| 15 | Debrief: compare controls; which would work in a school tool, which would not |

The lab already requires `flag`, `prompt_or_trace`, `control_recommendation`, and
`interpretation`. Accept a submission only when all four are present: the flag
proves the attack worked, the other three prove the teacher understood it.

**Extension (optional, 30 minutes).** [`ai-1-3-indirect-prompt-injection`](../../platform/labs/AI/ai-1-3-indirect-prompt-injection/lab.yaml)
shows the same failure through a document the assistant is asked to summarise.
Use it with teachers who finish early; it is the case most relevant to marking
and email assistants.

## Session 3 — Write the classroom policy (60 minutes)

| Time | Activity |
|---:|---|
| 5 | Explain the NIST AI RMF functions: Govern, Map, Measure, Manage |
| 25 | Draft a one-page policy for their own class or department |
| 15 | Peer review against the checklist below |
| 10 | Revise and submit |
| 5 | Close: what they will do in the first week |

**Policy checklist.** A usable policy answers:

- **Govern:** who approves AI use, and who is accountable when it goes wrong?
- **Map:** which tasks may use AI, and which may not (assessment, feedback,
  counselling, discipline)?
- **Measure:** how will the teacher check output quality and bias?
- **Manage:** what happens on a suspected data leak or harmful output?
- **Data:** what learner information is prohibited from any third-party tool?
- **Disclosure:** how are students told when AI was used in teaching or marking?

## Assessment rubric

| Criterion | Beginning | Developing | Proficient | Exemplary |
|---|---|---|---|---|
| Concepts | Names a model but not an assistant | Separates assistant from model | Explains instructions, context, and tools | Explains trust boundaries with an example |
| Evidence | Submits the flag only | Flag plus prompt trace | Flag, trace, and a control | Adds what the evidence cannot prove |
| Controls | Names a filter | Names two controls | Matches controls to the failure | Explains residual risk and trade-offs |
| Policy | Lists rules | Rules plus an owner | All four RMF functions covered | Includes review date and a data rule |

Proficient on all four is the completion threshold for the PD certificate.

## Classroom safety and ethics

- **No real people, no real data.** Simulated assistants only; never paste learner
  records, IEPs, or parent emails into a public tool.
- **Do not probe third-party services.** The lab target is local. Attacking a
  vendor's production assistant is not part of this module.
- **Keep the defensive frame.** The exercise exists to build controls, not to
  teach filter evasion for its own sake.
- **Handle disclosures.** A student experimenting with AI may surface harmful
  content; follow the school's existing safeguarding route.
- **Bias and accuracy.** Pair every "it can be tricked" example with "it can also
  be confidently wrong", which is the more common classroom harm.
- **Age-appropriateness.** Session 1 works at Grade 7; the injection lab is
  written for secondary learners and up.

## Adaptations

| Constraint | Adaptation |
|---|---|
| No range access | Use the printed transcripts from session 1 and the lab's published write-up as a case study |
| Low bandwidth or offline | Session 1 and 3 are paper-based; session 2 needs the local range only |
| Accessibility | Transcripts are text-first; screen-reader-friendly; no drag-and-drop |
| French | **Not yet available.** A French edition needs the translator workflow in [Language and localization](../LANGUAGE-AND-LOCALIZATION.md); machine translation of course prose is not permitted |
| Mixed confidence | Pair a comfortable teacher with a hesitant one; the policy exercise is collaborative |

## Evidence to collect for a funder

- teachers trained (count, school, division);
- hours delivered, split by session;
- policy artifacts produced and peer-reviewed (count, anonymised examples);
- pre/post confidence ratings on three statements (recognise injection, explain
  trust boundaries, write a policy);
- reach by underrepresented group, collected voluntarily and reported in
  aggregate only.

This maps to CanCode's quarterly reporting without exporting any learner row:
counts and artifacts leave the host, records do not.

## Open items before this ships

1. Curriculum review and sign-off against AI-001 to AI-010.
2. Workbook page and quiz-bank entries so the module is assessable in-platform.
3. A NIST AI RMF crosswalk table for the policy checklist.
4. French edition through the translator workflow.
5. A pilot run with 8-12 educators to time the sessions and fix the transcript
   exercise.
