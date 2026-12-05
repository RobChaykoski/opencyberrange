# A learner's day

What a learner actually does, from first sign-in to the next lab. This is the
page to hand a new instructor or a nervous learner; it answers "what will this
feel like?" without a diagram of containers.

```mermaid
flowchart LR
    A[Sign in] --> B[Catalogue or course]
    B --> C[Read the brief]
    C --> D[Launch lab<br/>desktop appears]
    D --> E[Work the exercise]
    E --> F[Capture evidence]
    F --> G[Submit]
    G --> H[Feedback and rubric]
    H --> I[Next lab or pathway]
```

## 1. Sign in

One account, one session. The catalogue shows the tracks and courses the learner
is enrolled in; nothing else is visible.

**What they notice:** no VPN setup on day one, no tool installation.

## 2. Choose the work

Two doors:

- **Course** — the instructor has ordered the labs; start at the next one.
- **Catalogue** — browse by track or intent, then open a lab.

Each lab page states the objective, the difficulty, the time, the workbook link,
and the hint ladder.

## 3. Launch

One button. In the background the platform creates an isolated session and a
desktop; in the foreground the learner waits a few seconds and sees a workspace.

**What they notice:** "I clicked Start and got a desktop." That is the whole
point of RangeBox — see [Why RangeBox exists](WHY-RANGEBOX.md).

## 4. Work

Terminal, browser, and GUI tools are already installed. The workbook sits beside
the lab; hints escalate from concept to command without giving the answer.

**What they notice:** the lab target is reachable, the tools are there, and
nothing they break affects anyone else.

## 5. Capture evidence

A flag proves completion. Evidence proves method: the command, the output, the
screenshot, the reasoning. The evidence form names what is required before the
learner starts, not after.

## 6. Submit and get feedback

Flags are checked server-side and rotate per session. Evidence is graded against
a rubric the learner can read — knowledge, execution, troubleshooting,
documentation, communication.

**What they notice:** the feedback is about how they worked, not only whether the
answer was right.

## 7. Continue

The learner profile shows completed labs, competencies with evidence, and what is
still **unmeasured**. There is no leaderboard and no public profile; progress is
theirs.

## A realistic first hour

| Minute | What happens |
|---:|---|
| 0–5 | Sign in, find the course, read the first lab |
| 5–10 | Launch; desktop appears; orientation |
| 10–25 | First attempt; one or two hints |
| 25–35 | Submit the flag; complete the evidence form |
| 35–45 | Read the feedback; start the next lab |

If a learner takes two hours, that is normal too. The platform does not reward
speed, and the rubric does not score it.

## When something goes wrong

The three lines from the [recovery model](LEARNER-RECOVERY-MODEL.md):

1. Refresh first — it reconnects to the same lab.
2. Reload the desktop before asking for help.
3. Submitted flags are safe; unsaved desktop work is not.
