# Learner recovery model

What happens when something goes wrong mid-class, and what the learner should do.
Written to be read aloud or pasted into a course announcement, because most
support tickets are one of these six situations.

## What survives, what does not

| Survives | Does not survive |
|---|---|
| Submitted flags and completions | Unsaved work inside the desktop |
| Evidence already submitted | Terminal scrollback after a desktop reload |
| Course enrolment and progress | The running lab container after a stop or expiry |
| The VPN configuration, until revoked | The current session's network state |

## Scenarios

| Situation | What happens | Learner action | Instructor action |
|---|---|---|---|
| **Browser refresh or close** | The session keeps running server-side; the page reloads into the same lab until the timer expires | Reopen the lab from the catalogue | None |
| **VPN disconnects** | Lab access stops; the session timer keeps counting | Reconnect the VPN, then reload the lab page | None; if it repeats, check the client config is still valid |
| **RangeBox crashes or freezes** | The desktop is gone; the container may be unhealthy | Use **Reload desktop**; if that fails, **Reconnect** | Restart the session if the panel shows unhealthy |
| **Machine sleeps** | The browser disconnects; the session continues until expiry | Wake, reload the page, reconnect | Warn the cohort not to close the lid mid-exercise |
| **Learner loses internet** | Same as sleep, without the local state | Reconnect when the network returns | None |
| **Learner accidentally stops the lab** | Containers stop; the session ends | Reopen the lab; a new session starts | Reassign the lab if it was course-scoped |
| **Session timer expires** | The timer warns under five minutes; at zero the containers stop | Reopen the lab; completed flags stay recorded | None, unless the expiry was unexpected |

## Why losing the desktop is not losing the work

The flag is submitted to the platform and recorded against the learner, not
stored in the container. A crashed desktop costs the learner their unsaved
scratch work and the current shell history; it does not cost them the completion
they already submitted. That distinction is worth stating to the class before the
first exercise.

## What to tell learners, in three lines

1. **Refresh first.** A page reload reconnects to the same lab; closing the
   browser does not end the session.
2. **Reload the desktop before asking for help.** It fixes most freeze and
   clipboard problems.
3. **Your submitted flags are safe.** Work inside the desktop that you have not
   saved is not.

## What still needs a human

- A session that stays unhealthy after a reload and a reconnect.
- Repeated VPN failures across several learners — that is a host or key problem,
  not a learner problem.
- A lab that launches but whose target is unreachable — open a ticket with the
  lab slug, the time, and what the panel showed.

## Prevention

- Ask learners to keep the lab tab open during the exercise and to plug in the
  laptop.
- Set the expectation that a break in connectivity is normal and recoverable.
- For shared classroom machines, use the short-session option once it ships;
  see the tracked exception for shared-computer controls.
