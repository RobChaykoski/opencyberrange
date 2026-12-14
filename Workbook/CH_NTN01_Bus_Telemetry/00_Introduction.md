# Chapter: Bus Telemetry and Ground Commands

This chapter opens the **non-terrestrial systems** track. It is about a system
you cannot touch: the only observables are a telemetry stream and a command
interface, and the only way to be sure of anything is to read them together.

## What this chapter covers

- housekeeping telemetry as evidence, not decoration
- identifying a failed reaction wheel from several fields at once
- testing a ground-segment policy against what the interface actually accepts
- choosing a control and stating what it does not cover

## Why it is separate from the automotive track

A vehicle has a CAN bus you can attach to; a spacecraft has a link and a stream.
The controls differ too — segmentation and IDS for a vehicle, command
authentication, nonce windows, and ground-segment authorisation for a bus. The
two tracks share the evidence discipline and nothing else.

## Exercises

| Exercise | Title | Focus |
|---|---|---|
| 1.1 | Bus Telemetry and Command Authentication | Triaging a stuck wheel and proving an unauthenticated mode change |

## What you should be able to do afterwards

- Say which subsystem failed and cite the timestamps that prove it
- Separate a fault in the data from a fault in the policy
- Argue for a control on its limits, not its marketing

## Safety and scope

Everything in this chapter runs against a simulator on the lab network. Nothing
transmits, no real spacecraft is contacted, and no ground station is real. The
telemetry is generated for teaching from a fixed seed.
