# CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check

**Track:** platform | **Level:** 3 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
A local workflow fixture uses an unpinned third-party action in a pull_request_target workflow and echoes a secret. Identify the pipeline flaw, simulate the exploit, and write a hardened workflow plus secret hygiene.

## Objective
Apply least-privilege CI permissions, pin actions by SHA, separate untrusted PR code, and scan dependencies.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /ci/workflows` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
(1) Inspect permissions and event triggers; (2) Simulate token exfiltration; (3) Write hardened workflow with `permissions: contents: read` and pinned SHAs; (4) Add Dependency-Check/Sonar gate summary.

## Hints
- (10m) `pull_request_target` with checkout of PR code is dangerous
- (35m) Token permissions default too broad
- (60m) A scan gate without fail policy is theatre.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: config evidence, triage note, remediation fix.

Answer these report questions:
- which boundary or configuration failed?
- what evidence proves it?
- how is the fix verified?

## Defensive takeaway
CI/CD is production infrastructure; treat triggers, tokens, third-party actions, and artifacts as attack surface.

## Concept check
trigger matrix; token permission table; 3-question quiz.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
