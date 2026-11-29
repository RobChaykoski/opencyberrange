# Recognition for help and contribution

Two behaviours we want to encourage are currently invisible or, worse, feel like
failure:

- **getting stuck and asking for help**, which is how learning actually works;
- **reporting a problem**, which is how the platform improves.

Both should be recognised. Recognition is not a grade, not points, and never a
public comparison. It is a line in the learner's own record and a badge they can
hide.

## Principles

1. **Help-seeking is a skill.** A learner who persists and then asks is doing
   better than one who quietly gives up.
2. **Contribution is work.** A confirmed bug report is a real contribution to the
   platform, and the reporter should be credited if they choose.
3. **No grade impact.** Nothing here changes an assessment or a competency.
4. **Opt-in identity.** A report may be anonymous; credit is offered, not assumed.
5. **No gaming.** Recognition is capped, confirmed by review, and never awarded
   for duplicates or invalid reports.
6. **No pressure.** A missed badge is not a loss; there are no streaks or timers
   attached.

## Recognitions

| Recognition | Trigger | Evidence | Notes |
|---|---|---|---|
| **Resourceful** | Stuck on a step for a threshold (for example 10 minutes or three failed attempts) and then opens a hint, walkthrough, or support | help-open event with the step and elapsed time | Once per lab; awarded even if the lab is later failed |
| **Quality Contributor** | Reports an issue that is confirmed and later fixed | issue lifecycle: reported → confirmed → fixed, with the reporter's credit choice | Credit offered at report time; anonymity preserved |
| **Guide** (later) | A submitted hint or fix is accepted | review record | Requires completed exercise and instructor review |
| **Mentor** (later) | Mentors a newcomer through their first lab | nomination and completion | Part of the graduate paths |

Names are professional and inclusive; they describe the contribution, not the
person's worth. The archive may later describe these as *guidance* and
*foundations* in its own voice.

## Data required

- **Time on step** — the workspace already knows the active step; record elapsed
  time and attempts per step, not keystrokes or screens.
- **Help events** — hint opened, walkthrough opened, support contacted, with the
  step and the elapsed time.
- **Issue lifecycle** — reported, acknowledged, confirmed, fixed, closed, with
  reporter identity or anonymous, and the credit choice.
- **No surveillance** — no keystrokes, clipboard, screen capture, or container
  state. Time and explicit actions only.

## Anti-gaming

- Cap Resourceful at once per lab and require an actual help action.
- A report counts only when confirmed and fixed; duplicates are linked, not
  re-awarded.
- No reward for opening help immediately with no attempt, and none for a report
  that cannot be reproduced.
- Review can revoke a recognition; the archive records the revocation, not a
  silent deletion.

## Boundary

- **Pilot 2:** the *Report an issue* control and help events are needed first;
  recognition follows once those exist.
- **Release 7:** Resourceful and Quality Contributor.
- **Later:** Guide and Mentor, tied to the graduate paths.

## Why this matters

If the only rewarded behaviour is finishing without help, learners learn to hide
confusion. If reporting a bug is invisible, only the persistent report. Rewarding
both turns the platform's own improvement into part of the learner's journey —
which is the point of the graduate paths.
