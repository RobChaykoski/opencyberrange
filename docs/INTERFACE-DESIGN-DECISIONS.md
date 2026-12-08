# Interface and experience decisions

The platform grew feature by feature; the interface now needs to behave like one
product. These decisions are ordered by what a first-time learner experiences,
and each one replaces a specific pattern that exists today.

## Principles

1. **One next action per screen.** A learner should never choose between three
   equally loud buttons. One primary action, the rest secondary.
2. **Explain, do not refuse.** A lock, a consent refusal, or a failed flag names
   the missing thing and where to fix it.
3. **Same origin, same certificate.** No invented hosts or ports; the workbook,
   the SPA, and the API live on the origin the learner typed.
4. **Progressive disclosure.** Beginner help is one line plus a control; expert
   detail is one click away, never removed.
5. **Status is honest.** "Not measured" is not "zero"; "unsigned" is not
   "signed"; "local clean room" is not "isolated enclave".
6. **Nothing destructive without a confirmation that states the cost.**

## Decisions

### D1. The dashboard has one primary action

**Today:** celebration banner, quiz CTA, first-exercise CTA, pills, ring, and
milestone cards can all compete above the fold.

**Decision:** above the fold there is exactly one primary button, chosen by
state: no completions → *Take me to my first exercise*; otherwise the next
unfinished exercise in the learner's journey; celebration stays a dismissible
banner, never a button cluster. Quizzes are secondary until a lab is complete.

**Acceptance:** at 0 completions, exactly one primary-styled button is visible
before the fold, and it leads to the first exercise.

### D2. The exercise workspace has one layout

**Today:** desktop, briefing, targets, flag, hints, and workbook are tabs plus
scroll-to links, with launch choices and banners above them.

**Decision:** a fixed three-part layout: **Workspace** (desktop or VPN),
**Briefing** (scenario, hostnames, hints), **Submit** (flag, workbook, evidence).
The tab bar never changes between labs. Banners appear inside the part they
concern.

**Acceptance:** a learner can name where to type, where to read, and where to
submit after one glance.

### D3. Beginner help is inline, once

**Today:** help live in the guide, the launch panel, the flag panel, and the
briefing.

**Decision:** one *First time here?* disclosure in the workspace and one line in
the flag panel; both link to the same guide section as the single source. Do not
repeat the whole text on every surface.

### D4. "Stuck?" is a first-class control

**Decision:** the first exercise shows *I'm stuck* next to the hint control with
three options: next hint, open walkthrough, contact instructor. Count usage per
option. A support request without a way to measure it is not support.

### D5. Courses and campaigns are one map

**Today:** the course page, the campaign page, and the exercise catalogue each
explain a different part of the same journey.

**Decision:** the campaign view is the map; the course page links into it; the
catalogue stays a flat list for search. No third narrative.

### D6. Admin surfaces are grouped by task, not by feature

**Decision:** *Run the platform* (health, release, backups), *Run the teaching*
(courses, cohorts, reviews), *Govern data* (contracts, retention, research).
Settings that only affect one course live on that course.

### D7. Every asynchronous action shows the same three states

**Decision:** queued → working with elapsed time → done or failed with a reason.
No spinner without text, no silent success, no silent failure. Lab launch
already does this; make it the pattern everywhere.

### D8. Empty states teach

**Decision:** an empty list says what will appear there and the one action that
creates the first item. "No data" is not an empty state.

### D9. Mobile is a first-class workspace, not a fallback

**Decision:** on small screens the workspace shows the desktop stream with one
collapsible *Briefing / Submit* sheet; no horizontal scrolling, no tiny tabs.

### D10. Colour is never the only signal

**Decision:** status uses text plus icon plus colour (lock, warning, success).
This also satisfies the accessibility gate.

### D11. Instructions are literal; the archive is poetic

**Decision:** instructional text follows `LANGUAGE-FOR-LEARNING.md` — plain
language, defined terms, no idiom, slang, memes, or heroic framing, one name for
one thing, grade 9–10 reading level. The 2040 archive voice appears only after a
pathway is complete, never in a task.

**Why:** comprehension is the first accessibility barrier. Generation-specific
language excludes adult learners and second-language readers as effectively as a
missing alt attribute.

### D12. The platform outlives its vocabulary

**Decision:** stable primitives (learner, evidence, artifact, consent, review) are
separated from changing vocabularies (domains, pathways, role names, archive
titles), which are versioned, deprecated rather than deleted, and reviewed once a
year against the profession. See `ADAPTIVE-PLATFORM.md`.

**Why:** if the content model is plural, the vocabulary must be able to change
without invalidating evidence or rewriting a learner's history.

### D13. Serious work, playful discovery

**Decision:** two registers. Labs, workbooks, and tasks stay professional and
assessed; Cyber DNA, Career GPS, naming, side paths, and the archive carry the
curiosity and play. Neither register leaks into the other, and nothing in the
discovery layer changes a grade. See `DISCOVERY-AND-PLAY.md`.

**Why:** learners stay for the work but return for the discovery. Confusing the
two makes the work feel like a game and the identity feel like a score.

## What we will not do

- No public ranking, leaderboard, or comparative score.
- No invented hosts, ports, or origins.
- No modal stack; one dialog at a time.
- No second navigation model for mobile.

## First slice

1. Dashboard single primary action (D1).
2. Consistent three-part workspace labels (D2).
3. *Stuck?* control on the first exercise with usage counts (D4).
4. Empty-state pass on the five most-visited learner pages (D8).
