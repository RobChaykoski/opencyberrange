# Active Directory and Kerberos — Ticket Granting in a Simulated Domain

**Track:** identity | **Level:** 3 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
`trailline` is a fully simulated directory fixture (JSON/LDAP-like endpoint, no live domain). An over-privileged application service account has a weak password and is exposed through an SPN. Enumerate the directory, identify the Kerberoastable service principal, and state the tiering fix.

## Objective
Explain Kerberos TGS-REP, find an exposed service principal, and propose tiered administration, gMSA, and strong key controls.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /directory/users` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Enumerate users/SPNs and find the account whose SPN is not a gMSA; (2) Explain what a service ticket reveals and what it does not; (3) Identify the privilege path from the account to a tier-1 asset; (4) Recommend gMSA/AES/strong password plus tier separation.

## Hints
- (10m) Filter `/directory/spns` for accounts with `msDS-GroupManagedServiceAccount: false`
- (30m) A service ticket is offline-crackable only if the key is weak
- (50m) Check the account's group membership against tier-1 nodes.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, triage note, control rationale.

Answer these report questions:
- which identity or trust boundary failed?
- which evidence supports the conclusion?
- what does the proposed control leave open?

## Defensive takeaway
Service accounts are identities; give them managed credentials, least privilege, and tier boundaries.

## Concept check
TGT/TGS flow; tiering table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
