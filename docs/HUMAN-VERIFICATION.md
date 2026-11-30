# Human verification

A lab is not verified because it builds, spawns, and accepts a flag typed by a
script. It is verified when a person follows the workbook, reaches the flag, and
the platform accepts it. This ledger records those runs.

- Source of truth: `docs/human-verification.yaml`
- Tally: `python scripts/human-verification.py`
- Validation: `python scripts/human-verification.py --check`

## The rule

A run counts only when the person reached the exercise's correct flag.

If the workbook produces the correct flag and the platform refuses it, the run
is **not** a pass. It is a defect, recorded against the lab, and fixed before
the lab is called verified. Refusing a correct flag is the worst outcome the
platform can produce: it punishes the exact behaviour the exercise is teaching.

## Kinds of run

| Kind | Who | What it proves |
|---|---|---|
| `author` | built or maintains the lab | the lab works end to end |
| `staff` | instructor, mentor, teaching assistant | the lab is usable by someone who teaches it |
| `fresh_eyes` | has not seen the lab before | the lab teaches without prior knowledge |

Author runs are evidence of function, not of teaching. The Pilot 2 gate counts
only `fresh_eyes`, because someone who wrote the workbook cannot judge whether
its first fifteen minutes make sense.

## Recording a run

Add one entry to `docs/human-verification.yaml` on the day of the run:

```yaml
  - id: HV-0003
    date: 2026-12-01
    person: <account>
    kind: fresh_eyes
    lab: linux-1-1-ssh-service-detection
    completed: true
    minutes: 12
    help: none
    first_flag_correct: true
    issues: []
    notes: >
      Found the SSH banner from the workbook's first step; no hint needed.
```

`minutes` is the first session start to the accepted flag, not the time spent
reading afterwards. `help` is `none`, `self_serve` (workbook, hints, search), or
`staff` (a person unblocked them).

Then run the tally. The script validates dates, kinds, known lab slugs, and that
a completed run did not have its first flag refused.

## What the tally reports

- runs, distinct people, distinct labs;
- the Pilot 2 gate: fresh-eyes runs that completed in fifteen minutes or less,
  with no help and a correct first submission;
- defects: runs with a refused flag, a failed lab, or no completion;
- labs verified only by their author, which are the next candidates for a
  fresh-eyes run.

## Relationship to platform records

The ledger is the human judgement. `lab_sessions`, `flag_attempts`,
`lab_completions`, and `lab_issues` are the machine record. When they disagree,
the machine record wins for timing and attempt counts, and the ledger wins for
whether the person understood the exercise. A defect entry should have a
matching `lab_issues` row so the fix is tracked in the product backlog as well.

## Current tally

| Run | Date | Person | Kind | Lab | Result |
|---|---|---|---|---|---|
| HV-0001 | 2026-11-26 | kokofan | author | `linux-1-1-ssh-service-detection` | completed, 92 min, no help |
| HV-0002 | 2026-11-30 | kokofan | author | `linux-1-2-multi-service-discovery` | **correct flag refused**, then accepted after seed cleared; 22 min |
| HV-0003 | 2026-11-30 | kokofan | author | `linux-1-3-service-interaction` | **correct flag refused**; seed cleared; workbook rendered unstyled (iframe cookie fix) |
| HV-0004 | 2026-11-30 | kokofan | author | `ai-1-2-jailbreak-policy-bypass` | **stale target image** refused the workbook step; all lab images rebuilt; deploys now refresh changed images |

Pilot 2 gate: **0/10** fresh-eyes runs. The four recorded runs are author runs
and do not count toward the gate; they are the baseline the fresh-eyes cohort
is measured against.
