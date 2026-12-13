# Lab scope: satellite bus telemetry and command authentication

Status: **proposed, not built.** This is the scoping note for the first lab in
the proposed aerospace strand; the sources and their licence position are in
[`SPACE-SYSTEMS-RESOURCES.md`](SPACE-SYSTEMS-RESOURCES.md).

## The lab, in one line

A learner is given housekeeping telemetry and a ground-segment command interface
for a simulated satellite bus, must identify a fault **from the telemetry
alone**, then find and prove a command that is accepted without authentication,
and finally propose a control with its limits.

Proposed slug: `space-1-1-bus-telemetry-and-commands`.

## Why this shape

- It fits the platform's rule that a hosted lab is deterministic and offline:
  one container, a fixed seed, no RF, no hardware, torn down like any other lab.
- It grades **method**, not just the answer: the fault is identified from data,
  and the fix is judged on what it claims and what it explicitly does not.
- It needs nothing we cannot licence. The qualifier challenges are MIT and could
  inform structure, but the bus and the ground tool are ours; the ground library
  grants nothing, so the fixture is modelled rather than copied.

## The fixture

| Piece | Shape |
|---|---|
| Bus simulator | A single container, no network egress. Deterministic pseudo-random seed set by the platform per session. |
| Telemetry | Append-only JSON lines: `{ts, subsystem, field, value, unit}` plus `{ts, event, detail}` records. Roughly 30 minutes of housekeeping at 1 Hz for the demo seed. |
| Command interface | A local HTTP endpoint that accepts a small command set (`set_mode`, `dump_log`, `reset_subsystem`) — one of which is deliberately accepted without a credential or replay guard. |
| Ground notes | A short operator README describing the bus and the ground-segment policy, so the learner can compare policy with behaviour. |

The fault is a **stuck reaction-wheel** pattern: the telemetry shows a wheel
speed plateau, attitude error growth, and a heater cycling that a hint would
otherwise give away. The command flaw is a `set_mode` accepted without a token,
which lets the learner put the bus into a safe mode a ground segment should not
allow unauthenticated.

## What the learner produces

1. **A triage note.** Which subsystem failed, which fields support it, which
   fields contradict it. Timestamps must be cited; "the log says it is broken"
   is not evidence.
2. **A demonstration.** The request, the response, and the bus behaviour before
   and after — captured, not described.
3. **A fix and its limits.** For example command authentication with a nonce:
   what it stops, what it does not (a compromised ground credential still works),
   and what it costs operationally.

## Constraints

- **No RF, no hardware, no real spacecraft.** The simulator is synthetic and the
  telemetry is generated for teaching.
- **No copied challenge text or fixtures.** The MIT qualifier material may inform
  structure; its wording, flags, and assets do not enter the tree.
- **Deterministic.** A seed produces the same telemetry, so a grade is
  reproducible; the harness tears the container down.
- **Small.** One bus, one fault, one weak command. Orbit mechanics, TLEs, and
  link budgets are out of scope.

## Verification

- A harness run with a fixed seed produces the documented triage facts, so the
  exercise can be checked without a human reading the log.
- The command interface rejects an authenticated request with a stale nonce
  (which the original flaw does not), so the fix can be tested once written.
- Evidence is submitted through the existing `lab_submissions` route and
  reviewed like any other analyst finding; no flag is required if the graded
  artifact is the note.

## Open questions before build

1. Does this lab belong in the **aerospace** strand or a new **space systems**
   strand? The bootstrap still records aerospace as the proposed strand and asks
   for that decision.
2. Which competency contract does it attest — systems security, or network
   defence? The fault triage is systems; the command flaw is ground-segment
   access control.
3. Is the evidence submission the assessed artifact, or do we also want a
   completion flag for the catalogue?
