# Pilot 2 instructor pack

One page for the person running the class. No architecture, no configuration —
just what to trust, what to say, and what to do when something breaks.

## 1. Why you can trust it

| Concern | What is true | What it means for you |
|---|---|---|
| Cheating | Flags are generated per session and graded server-side | A flag shared in a group chat fails. Learners have to repeat the method |
| Isolation | Each session gets its own network and containers | One learner breaking a machine cannot affect the room |
| Privacy | Learner records stay on your host; analytics suppress small cohorts | You can use the dashboard without exposing individuals |
| Minors | Under-18 accounts are excluded from analytics by default | Gradebook exports are the documented, audited exception |
| Review | Evidence is graded against a rubric you can see | You are judging method, not just a final answer |
| Audit | Admin export, impersonation, and security actions are logged | If something looks wrong, there is a trail |

You do not need to trust a vendor's claim. The platform is on your host, the tag
is signed, and the data stays where you put it.

## 2. What to tell learners on day one

Three lines, said out loud:

1. **Refresh first.** A reload reconnects to the same lab.
2. **Reload the desktop before asking for help.** It fixes most freezes.
3. **Submitted flags are safe.** Unsaved work inside the desktop is not.

Full table: [Learner recovery model](LEARNER-RECOVERY-MODEL.md).
Launch stages: [Learner launch flow](LEARNER-LAUNCH-FLOW.md).

## 3. Capacity in practice

The reference host is 12 vCPU and about 62 GB RAM. On that host:

| Figure | Value |
|---|---|
| Concurrent desktops the scheduler will start | **20** |
| Conservative planning number | **15** |
| Binding constraint | **CPU**, not disk or memory |
| Idle desktop cost | ~160–180 MiB RAM, 1–2% CPU |
| Disk per launch | 10 GB free required |

What that means: a class of 25 will not all hold a desktop at once. Either cap
the simultaneous exercise at 20, stagger two groups, or add CPU. Watch the
session panel rather than the disk graph — responsiveness degrades before space
runs out. Details: [RangeBox capacity](RANGEBOX-CAPACITY.md).

## 4. Why isolation improves learning

Learners take risks when a mistake is cheap:

- They can break a service, delete a file, or run an attack without harming a
  classmate's work, so they experiment instead of watching.
- They can fail privately. Nothing another learner does is visible, and no result
  is published.
- They can repeat a lab. A new session starts clean; the completion they already
  earned stays recorded.
- Assessment stays valid. Per-session targets and rotation mean the grade reflects
  the method, not a leaked answer.

That is the pedagogical argument for the isolation model: safety produces
practice, and practice produces competence.

## 5. The 15-minute first session

1. Sign in together; confirm everyone sees the same catalogue.
2. Launch one lab on the projector.
3. Read the objective aloud; show the workbook link and one hint.
4. Submit a wrong flag on purpose; show the rejection and the objective text.
5. Submit the right one; show the completion.
6. Open the evidence form; explain what a good submission looks like.
7. Say the three recovery lines and where the help ticket lives.

## 6. When to escalate

| Symptom | First action | If it persists |
|---|---|---|
| One lab will not launch | Relaunch once | Ticket with lab slug and time |
| Several learners lose VPN | Check one client config | Host or key problem — escalate |
| Dashboard looks empty | Check course dates and enrolment | Ticket with course ID |
| Desktop freezes | Reload desktop | Restart the session |
| A flag is rejected repeatedly | Re-read the exact objective | Ticket with the lab slug |

Do not put learner names, flags, or screenshots of real data in a ticket.
