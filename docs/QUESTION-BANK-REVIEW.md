# Question bank and human review

Every question the platform can ask lives in one reviewable place: the
Administration → Question banks → **All questions** view. It is admin-only,
because it contains the answers.

## Sources

| Source | Where it is authored | Key prefix |
|---|---|---|
| Certification | `platform/backend/app/data/certification-question-banks.yaml` | `cert:` |
| Lab | `platform/labs/**/quiz.yaml` | `lab:` |
| Track | `platform/labs/<track>/_track_quiz.yaml` | `track:` |
| Level | `level_quizzes` and `quiz_questions` tables (seeded content) | `level:` |

The aggregator reads all four every time the view loads, so a newly authored
question appears without an import step. A bank that fails validation is
skipped for that source, and the certification validation panel reports the
reason.

## What the reviewer sees

- the prompt, every option, and the correct answer;
- the explanation and reference;
- the source and the bank or lab it belongs to;
- the stable question key;
- the current review state, reviewer, and time;
- a note field for the next reviewer.

The correct option is labelled **Correct answer**, not just coloured, and the
letters A/B/C/D are decorative so the answer does not depend on position.

## Review states

| State | Meaning |
|---|---|
| `unreviewed` | No human has recorded a decision. |
| `reviewed` | A human checked the prompt, options, answer, and explanation against the objective. |
| `flagged` | A human found a problem; the note should say what needs fixing. |
| changed since review | The content hash no longer matches the reviewed version. It behaves as `unreviewed` until reviewed again. |

Review state is stored in `question_reviews`, keyed by institution and question.
The content hash covers prompt, options, correct index, and explanation. Editing
any of them invalidates the review automatically, so an approval never silently
covers new content.

## Position is not a clue

Banks are authored with the correct option first, which is convenient for
writing and useless for assessment. The API shuffles options per learner,
seeded by the attempt (exercise check) or the learner and level (level quiz),
and grades against the authored index. Practice sessions already stored and
used an explicit option order.

The summary in the review view reports how many questions are authored with the
answer first. That number is informational, not a defect: the shuffle is the
control.

## Adding or changing questions

1. Add the question to its source file or the level quiz table.
2. Keep the question id stable. The review key depends on it; renaming an id
   loses the review history.
3. Open the review view and check the prompt, all options, the answer, the
   explanation, and the reference.
4. Mark it reviewed, or flag it with a note.
5. Run the checks: `python scripts/audit-flag-rotation.py --check` is unrelated,
   but `python scripts/check-alembic-safety.py`, the backend suite, and the
   frontend suite all cover this surface.

## API

- `GET /api/admin/question-banks/all` — every question with review state.
  Optional query parameters: `source`, `status`, `q`.
- `POST /api/admin/question-banks/reviews` — `{key, status, note}`. Admin only.
- `GET /api/admin/question-banks` and `/{pathway_id}` — the certification bank
  browser, unchanged.
