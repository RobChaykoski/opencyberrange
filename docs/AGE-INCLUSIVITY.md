# Age inclusivity

Age is an inclusion dimension, not a marketing detail. A learner who is 17, 34,
or 61 should be able to open a beginner exercise without being told, implicitly
or explicitly, that the course is for someone else.

## Why the beginning pathway changed

The pathway was previously called **Beginning Cybersecurity** and its levels mapped to
grades 9-12. That framing did three harmful things:

- it told adults the course was not for them;
- it made the level numbers read as school years rather than difficulty;
- it made the exercises look juvenile even when the skills were ordinary
  workplace skills.

The pathway is now **Beginning Cybersecurity**, with levels **1-4** and a single
skill-and-difficulty chain. The content is unchanged in scope; the framing is
for any new learner.

## The rule

Learner-facing beginner content must not use:

| Avoid | Use instead |
|---|---|
| high school, grade 9-12 | beginning, foundations, level 1-4 |
| teacher | instructor, facilitator |
| classmate | another learner, a peer |
| school, school network, school account | organization, workplace, work account |
| trusted adult, guardian, counselor, principal | instructor, support person, someone you trust |
| student | learner |
| teen, kid, young | new learner, beginner |

"Parent process" and "parent directory" are technical terms and are allowed.

## Where it applies

- `platform/labs/Beginning Cybersecurity/**`
- `Workbook/CH_BC01_RangeBox_Foundations/**` through `CH_BC04_Applied_Challenges/**`
- the beginning-pathway section of `curriculum-manifest.yaml`
- the beginning-pathway levels in `platform/backend/app/scripts/seed_curriculum.py`

The gate is `python scripts/check-age-inclusive.py`. It runs in the Quality
workflow with the other inclusive-language checks.

## Copy standard

- Write to the task, not the age: "Open the terminal" rather than "Now that you
  are in high school…".
- Use workplace and community examples that work at any age: a shared inbox, a
  public website, a lost phone, a forwarded message.
- Keep scenarios fictional and free of real people or real organizations.
- Do not make a learner's age, school, or family situation part of the puzzle.
- If a scenario needs a person to report to, use **instructor**, **support
  person**, or **someone you trust**.
