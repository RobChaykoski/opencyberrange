# Chapter: Bus Telemetry and Ground Commands

This chapter opens the **non-terrestrial systems** track. It is about a system
you cannot touch: the only observables are a telemetry stream and a command
interface, and the only way to be sure of anything is to read them together.

## What this chapter covers

- housekeeping telemetry as evidence, not decoration
- identifying a failed reaction wheel from several fields at once
- testing a ground-segment policy against what the interface actually accepts
- choosing a control and stating what it does not cover

## Before you start

You should be comfortable with:

- HTTP requests and responses, including status codes;
- JSON objects and arrays;
- reading and editing a short Python 3 script;
- introductory security ideas: authentication, authorization, and logging.

You do **not** need prior spacecraft experience. The exercise explains the
subsystems it uses.

## Why it is related to, and different from, automotive security

Automotive and spacecraft systems share principles: authentication,
authorization, segmentation, monitoring, and safety engineering. Their
implementations and constraints differ. A vehicle has a CAN bus you can attach
to; a spacecraft has a link and a stream, and the round trip may be minutes with
no physical access. The controls differ too: segmentation and IDS for a vehicle;
command authentication, nonce windows, and ground-segment authorization for a
bus. The two tracks share the evidence discipline, not an identical control set.

## What is simulated

- The bus, ground interface, telemetry, and command responses are a simulator on
  the lab network.
- The telemetry is generated from a fixed seed for reproducible exercises.
- Nothing transmits, no real spacecraft is contacted, and no ground station is
  real.
- You may call the telemetry and command endpoints in this lab. Do not treat the
  interface as a model of any real mission's command security.

## Exercises

| Exercise | Title | Focus |
|---|---|---|
| 1.1 | Bus Telemetry and Command Authentication | Triaging a stuck wheel and proving an unauthenticated mode change |

## What you should be able to do afterwards

- Identify an anomalous subsystem from at least two corroborating telemetry
  fields, with timestamps.
- Distinguish a physical fault, stable operation, and a telemetry fault.
- Demonstrate that a command interface accepts an unauthenticated or replayed
  command, and verify the resulting state.
- Explain authentication, authorization, freshness, and replay protection, and
  name what each control does and does not cover.
- Prioritize the operational and security findings in a short triage note.

## Background: reaction wheels and housekeeping

A **reaction wheel** is a spinning mass used to control a spacecraft's attitude
without expelling propellant. Changing its spin changes the spacecraft's
orientation. **Attitude error** is how far the craft is from the orientation it
wants. **Housekeeping telemetry** is the periodic health stream: wheel speeds,
temperatures, heater duty, power, and mode.

A wheel that stops responding can show a speed plateau, growing attitude error,
and changed heater cycling. A frozen telemetry value can look similar, which is
why the exercise asks for corroborating fields.

## Safety and scope

Everything in this chapter runs against a simulator on the lab network. Nothing
transmits, no real spacecraft is contacted, and no ground station is real. The
telemetry is generated for teaching from a fixed seed.
