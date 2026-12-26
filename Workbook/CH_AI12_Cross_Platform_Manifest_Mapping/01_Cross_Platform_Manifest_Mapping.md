# Cross-Platform Manifest Mapping (AST10)

**Track:** ai | **Level:** 5 | **Difficulty:** intermediate | **Time:** 60 minutes

## Scenario
Map two fictional platform manifests to one reviewed schema. Identify fields whose meaning changes across platforms (permissions, scopes, URLs), write a portability warning, and define a safe import rule.

## Objective
Normalise heterogeneous skill manifests without silently changing semantics.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /manifests/platform-a` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Diff schemas and semantics; (2) Build field mapping table; (3) Flag ambiguous/meaning-changing fields; (4) Write import rule rejecting ambiguous mappings.

## Hints
- (10m) The same field name may mean different scope
- (25m) Unknown fields must not be dropped silently
- (45m) Safe import should be explicit and logged.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: manifest diff, decision, reason, control and verification.

Answer these report questions:
- what exact field or instruction supports the decision?
- what control prevents recurrence?
- how is it verified?

## Defensive takeaway
Cross-platform import is a translation risk; make semantics explicit, fail closed on ambiguity, and keep a reviewed mapping.

## Concept check
mapping table; portability warning template; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
