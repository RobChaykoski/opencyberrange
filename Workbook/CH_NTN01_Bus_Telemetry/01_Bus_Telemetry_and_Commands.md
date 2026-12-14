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
subsystem and field, then compare the first half of the window with the second.

```bash
python3 - <<'PY'
import json, statistics
rows = json.load(open('telemetry.json'))
def vals(sub, field):
    return [r['value'] for r in rows if r['subsystem'] == sub and r['field'] == field]
for sub, field in [('rw1','speed_rpm'), ('rw2','speed_rpm'), ('rw3','speed_rpm')]:
    v = vals(sub, field); h = len(v)//2
    print(sub, field, round(statistics.pstdev(v[:h]),2), '->', round(statistics.pstdev(v[h:]),2))
PY
```

One wheel's spread collapses while the others keep theirs. Find the corroborating
fields before you commit to an answer: the attitude error and the heater duty
both change with it.

## Task 3: Read the Policy, Then Test It

```bash
curl -s http://<bus>:8080/ground/notes
curl -s -X POST http://<bus>:8080/command \
  -H 'Content-Type: application/json' \
  -d '{"command":"set_mode","mode":"safe"}'
```

The notes state the policy. The second command asks whether the bus applies it.
Record the request, the response, and the mode the bus reports afterwards — a
claim about a command needs the before and after, not just the response.

## Task 4: Choose a Control

Propose the control you would ship for the ground segment. For each, say what it
stops and what it leaves open:

- command authentication (signing or a bearer credential)
- nonce plus validity window (replay protection)
- authorisation per role at the ground segment
- alerting on mode changes with no command record

A single control rarely covers the whole path. Say which combination you would
ship first and why.

## Analysis Questions

Answer in your own words, citing telemetry timestamps and command output.

1. Which subsystem failed, and which fields support that conclusion?
2. Which fields argue against your conclusion, and how did you rule them out?
3. What does the command interface accept that the stated policy forbids?
4. What does your proposed control stop, and what does it leave open?
5. If the wheel fault and the command flaw were both real, which would you
   report first, and why?

## Reporting

Submit your triage note, the captured command demonstration, and your control
rationale. The note is the assessed artefact; the flag on this page exists for
catalogue parity and is not the grade.
