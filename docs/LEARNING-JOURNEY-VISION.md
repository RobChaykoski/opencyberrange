# Learning journey vision

The next differentiator is not more labs. It is helping a learner answer three
questions after every exercise: **what should I learn next, why does it matter,
and where could it lead me.**

This page records the direction and, just as importantly, what does **not** get
built during Pilot 2. Pilot 2 measures whether a stranger can succeed; new
journey features wait for that evidence unless they directly reduce support
requests.

## Already present

| Capability | Where it lives today |
|---|---|
| Connected labs and campaigns | `journey` blocks, campaign manifests, `/campaign` view |
| Unlock reasons | `/api/campaigns/{id}/labs/{slug}/access` |
| Skills and outcomes per lab | `learning_outcomes`, `mapped_skills`, competency contracts |
| Evidence portfolio | evidence records, `/evidence`, export with consent |
| Cyber DNA and career direction | profile archetypes, Career GPS surfaces |
| Recognition without ranking | achievements, celebration wall, opt-out |
| Impact framing | `/impact` page |

## The twelve ideas, mapped

| # | Idea | Existing base | Gap | When |
|---|---|---|---|---|
| 1 | Learning GPS: three next steps after a lab | campaign graph, prerequisites, competencies | suggestion endpoint and one card | **Pilot 2 if cheap** |
| 2 | Why this skill matters | `mapped_skills`, `defensive_skills`, lab outcomes | one line per lab, authored once | **Pilot 2** |
| 3 | Career discovery from behaviour | Cyber DNA, Career GPS | connect completions to pathways | post-pilot |
| 4 | Reflection after each exercise | workbook answers | one prompt stored with evidence | post-pilot |
| 5 | Confidence tracking | surveys (scale) | per-exercise, longitudinal view | post-pilot |
| 6 | "I got stuck here" | hint usage, support | step-level marker and rollup | **Pilot 2** |
| 7 | Instructor pain-point analytics | analytics dashboards | aggregate by lab and step | post-pilot |
| 8 | Learner portfolio / skills transcript | evidence, export, badges | narrative transcript view | post-pilot |
| 9 | Collaborative learning | community events | solution sharing after completion | post-pilot |
| 10 | Meaningful impact metrics | impact page | replace counts with growth statements | post-pilot |
| 11 | Day-one success dashboard | dashboard | a first-win panel | **Pilot 2** |
| 12 | Journey narrative | evidence + campaign | generated prose from verified work | post-pilot |

## What ships during Pilot 2

Only the items that reduce the chance a learner stalls or a support request goes
unanswered:

1. **"Why this skill matters"** — one sentence per lab, derived from the existing
   outcomes and defensive skills; no new authoring system, reviewed once.
2. **"I got stuck here"** — a marker on the current step that records lab, step,
   and workbook page, and feeds the instructor view. Pairs with the Report an
   issue control in `PILOT-2-OPERATIONS.md`.
3. **Learning GPS, smallest form** — after a completed lab, show up to three
   next labs chosen from the campaign graph (unlocked, same stage or next
   stage), each with its why-line. No new recommendation engine.
4. **Day-one success panel** — first lab, first flag, first skill, first
   milestone, and the next recommended step.

Everything else waits. A recommendation engine, narrative generation, community
sharing, and a transcript generator are post-pilot projects that need evidence
about what learners actually ask for.

## Design constraints

- Suggestions come from **verified evidence**, not from what a learner clicked.
- "Why this matters" is one sentence, not a marketing paragraph.
- No ranking, no leaderboard, no public comparison.
- Confidence and reflection are learner-owned and exportable; they are evidence,
  not telemetry.
- A suggestion that cannot be explained ("because the graph says so") is not a
  suggestion.

## Success signals

- Fewer "what do I do next?" support messages.
- More second-lab starts within a session.
- Reflection and confidence answered, not skipped.
- Instructors can name the three most common stuck points after 50 learners.

## Decision

Do not start items 3–12 until the Pilot 2 gate is reported. Items 1, 2, 6, and
11 are small, observable, and reduce support load; they are the only journey
work allowed during the pilot.
