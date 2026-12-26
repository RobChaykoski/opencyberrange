# Open vSwitch and Mininet Virtual Networks

**Track:** neteng | **Level:** 8 | **Difficulty:** advanced | **Time:** 90 minutes

## Scenario
A mock Open vSwitch/Mininet topology has three hosts across two VLANs and one OpenFlow rule that strips VLAN tags, allowing cross-VLAN communication. Inspect flows, reproduce the leak in the simulator, fix the flow, and verify isolation.

## Objective
Understand virtual switching, VLAN isolation, and OpenFlow flow inspection in a simulated topology.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /ovs/switches` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Read topology and flow table; (2) Simulate cross-VLAN ping; (3) Fix flow rule to preserve VLAN; (4) Verify isolated and intended paths.

## Hints
- (10m) Look for `actions=strip_vlan`
- (35m) Hosts in different VLANs should not ARP
- (60m) Flow priority and match fields matter.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, control rationale.

Answer these report questions:
- what is the intended network path?
- what evidence proves the gap?
- what does the fix leave open?

## Defensive takeaway
Virtual networks have the same isolation risks as physical ones; inspect flows and test cross-VLAN paths.

## Concept check
VLAN/flow table; isolation tests; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
