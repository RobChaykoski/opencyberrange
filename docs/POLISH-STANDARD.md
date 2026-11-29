# Polish standard

Polish is not decoration. It is the set of small, consistent behaviours that let
a learner trust the platform and keep their attention on the work. This is the
review rubric for every screen, and it applies to a pilot build as much as a
public release.

A screen is not done because it works. It is done when it behaves well in every
state a learner can reach.

## The twelve rules

1. **One primary action.** One primary-styled control per view; everything else
   is secondary or a link.
2. **Every async action has three states.** Queued, working with elapsed time,
   then done or failed with a reason. No spinner without words, no silent
   success, no silent failure.
3. **Errors say what happened, then what to do.** In that order, without blame,
   with a way forward or a way to ask for help.
4. **Empty states teach.** They say what will appear and the one action that
   creates the first item.
5. **Destructive actions state the cost.** Confirmation names what is lost, not
   "are you sure".
6. **Focus is always visible.** Keyboard reachability is assumed, tab order
   matches visual order, and Escape closes what it opened.
7. **Nothing shifts under the pointer.** Reserve space for loading content;
   avoid layout shift while a learner is aiming.
8. **Text is the interface.** Labels, buttons, and errors follow
   `LANGUAGE-FOR-LEARNING.md`; no control is labelled by icon alone.
9. **Colour is never the only signal.** Status carries text and icon too.
10. **Consistency beats cleverness.** Same word, same place, same behaviour for
    the same action across screens.
11. **The back button works.** Every navigation state is a URL, and refresh does
    not lose a learner's place.
12. **A dead end is a defect.** Every screen offers a next action, a way back, or
    a way to ask for help.

## Per-screen checklist

### Copy

- [ ] Title says what the screen is for, in the learner's words.
- [ ] Primary action is a verb the learner recognises.
- [ ] Errors name the problem and the next step.
- [ ] No jargon without a definition; no idiom or genre language.
- [ ] Empty and loading states read as sentences, not labels.

### State

- [ ] Loading, empty, error, success, and permission-denied states exist.
- [ ] Long actions show progress and elapsed time.
- [ ] Failure is recoverable in place (retry, back, or support).
- [ ] A refresh or revisit lands in the same place.
- [ ] Expired sessions preserve completed work.

### Interaction

- [ ] One primary action; secondary actions visually quieter.
- [ ] Confirmation for anything destructive, naming the cost.
- [ ] Keyboard-only path exists for the whole task.
- [ ] Focus returns to a sensible place after a dialog closes.
- [ ] No action depends on hover.

### Visual

- [ ] Contrast meets WCAG AA for text and controls.
- [ ] Spacing follows the existing scale; alignment is intentional.
- [ ] Long text wraps; nothing truncates a needed instruction.
- [ ] The layout works at 320 px, 768 px, and wide desktop.
- [ ] Screenshots and diagrams are readable at 100%.

### Trust

- [ ] The screen never implies verification it does not have.
- [ ] "Not measured" is shown as not measured, never as zero.
- [ ] Personal data is shown only where it is needed.
- [ ] The learner can leave, export, or delete from here where relevant.

## Review process

1. **Design review before code** for any new screen: one paragraph, one sketch,
   the states above.
2. **Implementation review** checks the checklist, not only the tests.
3. **Fresh-eyes pass** on a pilot screen: someone who has not seen it tries the
   task while the reviewer stays silent.
4. **Polish backlog** for anything found after the pilot, classified as blocker,
   high, medium, or cosmetic.

## Severity

| Level | Example | Response |
|---|---|---|
| Blocker | A learner cannot tell what to do, or loses work | Fix before the next session |
| High | Confusing state, silent failure, inaccessible control | Fix before the release |
| Medium | Inconsistent wording, awkward layout | Schedule |
| Cosmetic | Spacing, icon weight | Backlog |

## What polish is not

- Not more features.
- Not animation for its own sake.
- Not a redesign while a learner is mid-task.
- Not a reason to change the work language; the lab stays professional.

## Release gate

No screen ships with: an unlabelled control, a silent failure, a destructive
action without a stated cost, a dead end, or a contrast failure. Those five are
blockers, not backlog.
