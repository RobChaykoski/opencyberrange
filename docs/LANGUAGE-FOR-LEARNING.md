# Language for learning

Comprehension is the first accessibility barrier, and it is usually the cheapest
one to remove. Generation-specific language — slang, memes, era references,
idioms — excludes anyone outside that reference set, including many adult
learners, second-language readers, and anyone reading under pressure.

This guide governs instructional text: lab briefings, workbooks, interface copy,
and help. It does not govern the learner's own archive narrative, which is their
voice, after completion.

## Rules

1. **Plain language first.** One idea per sentence. Active voice. Concrete verbs.
2. **Define a term the first time it appears** — in the sentence, not in a
   glossary the learner must leave the page to open.
3. **No idioms or metaphors that need cultural knowledge** ("piece of cake",
   "hit the ground running", "boil the ocean"). Say the thing.
4. **No memes, slang, or era references** in instructional text. They date
   quickly and exclude quietly.
5. **No heroic or military framing in instructions.** "You are an analyst with
   access to this host", not "you are an elite operator".
6. **One name for one thing.** Desktop, terminal, briefing, flag, submission —
   the same word everywhere. Synonyms in instructions create doubt.
7. **Numbers and units stated plainly** ("port 22", "about 15 minutes"), not
   "a couple", "a bit", "a while".
8. **Reading target:** aim for a grade 9–10 reading level in instructions.
   Technical terms are allowed once defined; long noun stacks are not.
9. **Errors say what happened and what to do**, in that order, without blame.
10. **The archive voice never appears in instructions.** Steward, Cartographer,
    and the 2040 framing are post-completion narrative only.

## Review checklist

- [ ] Every acronym expanded on first use.
- [ ] No idiom, meme, slang, or pop-culture reference.
- [ ] No assumed operating system, browser, or prior knowledge.
- [ ] The same action always uses the same word.
- [ ] Screenshots match the current interface and are readable at 100%.
- [ ] Success criteria are stated in the same words as the submit control.
- [ ] A first-time reader can say what to do next after one pass.

## Testing

- Read the first lab aloud to someone outside the field; note every pause.
- Ask a fresh reader to explain the goal in their own words before they act.
- If a sentence needs a second read, rewrite it; if a term needs a diagram,
  the term is doing too much work.
- Keep the automated inclusivity gate (`check-inclusive-language.py`) and the
  beginner-help coverage gate; they catch vocabulary drift and missing answers,
  not sentence complexity.

## Relationship to the archive

The learner's journey may be poetic because it is theirs. The instruction they
follow to get there must be literal, because it is load-bearing. A learner who
cannot understand the task never reaches the narrative.
