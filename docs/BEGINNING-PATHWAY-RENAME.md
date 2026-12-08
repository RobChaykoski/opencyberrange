# Beginning Cybersecurity pathway rename

Date: 2026-11-30

The beginner pathway was previously named **Beginning Cybersecurity** and used levels 9-12.
This page records the rename, the age-inclusivity reason, and the data-impact
audit.

## What changed

| Before | After |
|---|---|
| Track `beginning-cybersecurity`, name "Beginner Cybersecurity" | Track `beginning-cybersecurity`, name "Beginning Cybersecurity" |
| Levels 9, 10, 11, 12 | Levels 1, 2, 3, 4 |
| `beginning-cybersecurity-1-1-…` | `beginning-cybersecurity-1-1-…` |
| `CH_HS09_Grade_9_RangeBox_Basics` | `CH_BC01_RangeBox_Foundations` |
| `CH_HS10_Grade_10_RangeBox_Basics` | `CH_BC02_Command_Line_Files_Networks` |
| `CH_HS11_Grade_11_Defensive_Security` | `CH_BC03_Defensive_Evidence` |
| `CH_HS12_Grade_12_Applied_Cybersecurity` | `CH_BC04_Applied_Challenges` |
| `mkdocs-highschool.yml` | `mkdocs-beginning.yml` |

The workbook paths moved with the chapters, so the learner URL is now
`/wiki/range/beginning-cybersecurity/...`.

## Why

- **Age inclusivity.** "Beginning Cybersecurity" and grades 9-12 told adults the course was
  not for them. The pathway is for any new learner. See
  [Age inclusivity](AGE-INCLUSIVITY.md).
- **Difficulty impression.** Level numbers 9-12 read as school years and
  suggested advanced content. The pathway is beginner work that ramps to
  intermediate; levels 1-4 say that honestly.
- **Consistency.** Other tracks use 0/1/2 or 1/2/3. The beginner pathway now
  uses 1-4, and the workbook exercises are 1.1 through 4.2.

## Progression

Each exercise depends on the one before it. The first exercise of each level
depends on the last exercise of the previous level. Difficulty is `beginner`
through 2-4; 2-5, 2-6, and levels 3-4 are `intermediate`.
`tests/test_beginning_pathway.py` enforces the chain and the non-decreasing
difficulty.

## Data-impact audit

Command: compare the competency contract for every renamed lab at `HEAD` with
the regenerated contract.

Result:

- **0 competency-id or weight changes** across the 18 labs.
- 4 difficulty labels changed from `beginner` to `intermediate`:
  `2-5-rangebox-log-review`, `2-6-rangebox-beginner-challenge`,
  `3-1-rangebox-log-detective`, `4-1-devfest-community-portal`.
- Prerequisites changed to the single skill chain described above.

Why this does not change Cyber DNA or Career GPS:

- DNA affinity uses the lab `category` and track slug. Categories are unchanged,
  and neither the old nor the new track slug is in an affinity track set.
- GPS and the competency radar use the competency ids and weights stored on each
  completion. Those ids and weights are unchanged, and existing completions keep
  their stored mapping snapshots.
- `difficulty` affects next-lab ordering and the advanced-lab bonus, not the
  beginner→intermediate scores. No lab moved to `advanced`.
- The rename migration (`0079_beginning_cybersecurity`) updates `labs.slug`,
  `levels.level_number`, and `labs.workbook` by id. Completions reference
  `lab_id`, so completion history is preserved.

If a later change does alter competency ids or weights, record the reason and
the affected labs here before release.
