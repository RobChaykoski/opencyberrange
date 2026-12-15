# Exercise 1.1: Bus Telemetry and Command Authentication

## Before You Begin

- [ ] Launched the exercise and opened the RangeBox desktop
- [ ] A terminal open
- [ ] The **bus** address from the panel
- [ ] `python3` and `curl` available

## Scenario

Orbital Relay is a small satellite. Its ground segment keeps one rule: every
command is authenticated, and none can be replayed.

The bus is modelled in this lab and has been serving housekeeping for half an
hour. Two things are wrong, and only one of them is visible in the telemetry:

- a reaction wheel has stopped responding, and
- the ground interface accepts a state change without asking who sent it.

You cannot touch the spacecraft. Your only evidence is the telemetry stream and
the command interface, which is exactly the position a ground-segment analyst is
in.

## Your Objectives

- Read the housekeeping stream and separate signal from noise
- Identify the failed subsystem from at least two independent fields
- Show that the command interface accepts a mode change with no credential
- State a control that would prevent it, and what that control does **not** cover

## Background: Housekeeping Telemetry

A satellite bus reports a few hundred fields continuously. The interesting ones
here are per-reaction-wheel speed, attitude error, heater duty, and the current
mode. Rates are fixed, so the shapes matter more than the values:

- a healthy wheel oscillates slowly around a set point;
- a healthy attitude error stays near zero and drifts only slightly;
- a heater follows thermal load, which tracks wheel work.

The stream is generated from a fixed seed, so two runs of this exercise show the
same shape.

## Task 1: Fetch and Look

```bash
curl -s http://<bus>:8080/telemetry > telemetry.json
python3 -c "import json;rows=json.load(open('telemetry.json'));print(len(rows));print(rows[:3])"
```

Each row is `{ts, subsystem, field, value, unit}`. There is no field called
"status" and nothing is labelled as a fault — that judgement is yours.

## Task 2: Compare Halves

A field that stops moving is as interesting as one that moves too much. Group by
subsystem and field, **sort by timestamp**, then compare the first half of the
window with the second. Unsorted samples make the halves meaningless.

```python
import json, statistics
rows = json.load(open('telemetry.json'))
rows.sort(key=lambda r: r['ts'])

def series(sub, field):
    return [r for r in rows if r['subsystem'] == sub and r['field'] == field]

def vals(sub, field):
    return [r['value'] for r in series(sub, field)]

for wheel in ('rw1', 'rw2', 'rw3'):
    v = vals(wheel, 'speed_rpm')
    h = len(v) // 2
    print(wheel, 'speed', round(statistics.pstdev(v[:h]), 2), '->',
          round(statistics.pstdev(v[h:]), 2), 'last', v[-1])

for sub, field in (('bus', 'attitude_error_deg'), ('thermal', 'heater_duty_pct')):
    v = vals(sub, field)
    h = len(v) // 2
    print(sub, field, round(statistics.pstdev(v[:h]), 3), '->',
          round(statistics.pstdev(v[h:]), 3), 'last', v[-1])
```

One wheel's spread collapses while the others keep theirs. A low spread alone
does not prove a wheel stopped. Rule out the alternatives before you commit:

| Explanation | What you would see | How to check |
|---|---|---|
| Wheel stopped responding | Speed plateaus, attitude error grows, heater cycling changes | Compare all three fields over the same interval |
| Wheel operating normally | Speed oscillates around a set point, attitude error stays small | Check both halves and the last values |
| Telemetry frozen or lost | The value stops changing but other fields for the same subsystem keep updating | Compare timestamps and neighbouring fields |
| Wheel-controller fault | Speed may be plausible but commanded speed and attitude diverge | Correlate commanded speed, attitude error, and heater duty |

The exercise is designed so the three corroborating fields agree. Say which
fields you used and which alternative you ruled out.

## Task 3: Read the Policy, Then Test It

First record the current mode. There is no dedicated mode endpoint; read the last
`bus` / `mode` row from the telemetry:

```bash
python3 -c "import json;r=json.load(open('telemetry.json'));m=[x for x in r if x['subsystem']=='bus' and x['field']=='mode'];print(m[-1])"
```

Then read the policy:

```bash
curl -s http://<bus>:8080/ground/notes
```

Send a mode change with no credential. If the bus is already in `safe`, choose
`nominal` so the test has an observable transition; otherwise use `safe`.

```bash
curl -s -i -X POST http://<bus>:8080/command \
  -H 'Content-Type: application/json' \
  -d '{"command":"set_mode","mode":"nominal"}'
```

Record:

1. the mode before the command;
2. the request body and headers;
3. the HTTP status and response body;
4. the mode after the command, read the same way as step 1.

A claim about a command needs the before and after, not just the response. If
the mode was already the requested value, say so and repeat with a different
mode; a no-op does not prove the interface accepted a change.

## Task 4: Test Authentication and Replay

The interface accepted the request with no credential. Test the related claims
separately; one accepted request does not prove every control is missing.

| Test | Request | What a correct interface does | What did this one do? |
|---|---|---|---|
| No credential | `POST /command` with only the JSON body | Reject with `401` |  |
| Invalid credential | Add `Authorization: Bearer not-a-token` | Reject with `401` |  |
| Replay | Send the same accepted body a second time | Reject as stale or replayed |  |
| Fresh command | Send a new command | Accept only if authenticated and authorized |  |

```bash
# Invalid credential
curl -s -i -X POST http://<bus>:8080/command \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer not-a-token' \
  -d '{"command":"set_mode","mode":"nominal"}'

# Replay: send the same accepted body again
curl -s -i -X POST http://<bus>:8080/command \
  -H 'Content-Type: application/json' \
  -d '{"command":"set_mode","mode":"nominal"}'
```

Record the status and body for each. If the replay is accepted, the interface has
no freshness or nonce check even though the policy says commands must not be
replayable.

## Task 5: Choose a Control

Propose the control you would ship for the ground segment. For each, say what it
stops and what it leaves open:

- command authentication (signing or a bearer credential)
- nonce plus validity window (replay protection)
- authorisation per role at the ground segment
- alerting on mode changes with no command record

A single control rarely covers the whole path. Say which combination you would
ship first and why.

## Task 6: Triage Rubric

The triage note is graded against evidence, not completion. Include one row per
dimension:

| Dimension | Required evidence |
|---|---|
| Telemetry investigation | Timestamped observations and the before/after statistic |
| Fault identification | At least two corroborating measurements |
| Alternative explanations | At least one competing diagnosis and why you ruled it out |
| Security investigation | Command request, response, and verified state change |
| Control selection | Authentication, authorization, and replay-prevention rationale |
| Risk prioritization | Which finding you would report first, and why |

## Analysis Questions

Answer in your own words, citing telemetry timestamps and command output.

1. Which subsystem failed, and which fields support that conclusion?
2. Which fields argue against your conclusion, and how did you rule them out?
3. What does the command interface accept that the stated policy forbids?
4. Did the interface distinguish a valid command, an unauthenticated command,
   an invalid credential, and a replay? What did each test show?
5. What does your proposed control stop, and what does it leave open?
6. If the wheel fault and the command flaw were both real, which would you
   report first, and why?

## Reporting

Submit your triage note, the captured before/after mode evidence, the command
tests, and your control rationale. The note is the assessed artefact; the flag on
this page exists for catalogue parity and is not the grade.
