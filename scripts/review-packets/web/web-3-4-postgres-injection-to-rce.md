# Contract review: web-3-4-postgres-injection-to-rce

- Track: **Web**
- Difficulty: advanced
- Expected duration: 75 minutes
- Review status: `baseline_derived`
- Reviewed at: not reviewed
- Workbook: `wiki/range/webpt/CH_WEB03_Advanced_Exploitation/04_Postgres_Injection_To_RCE/`
- Test steps: 8
- Flag required: yes

## Current competencies

| ID | Name | Weight |
|---|---|---:|
| `WEB-009` | Input Validation | 0.4 |
| `WEB-013` | SQL Injection | 0.3 |
| `WEB-014` | Cross Site Scripting | 0.2 |
| `WEB-017` | Directory Traversal | 0.1 |

## Evidence

| Type | Weight | Source | Validation |
|---|---:|---|---|
| flag | 0.35 | `lab.flag` | exact_match |
| validation_step | 0.35 | `platform/tester/manifests/web-3-4-postgres-injection-to-rce.yaml` | all_steps_pass |
| analyst_answer | 0.2 | `workbook.analysis_questions` | rubric |
| artifact | 0.1 | `submitted_artifact` | rubric |

## Assessment criteria

- Submit the correct flag.
- Pass every automated test step in the lab manifest.
- Write a short incident note naming the vulnerable parameter, the injection class, and the database privilege that allowed command execution.
- Write one detection query or rule for SQL keywords in the request path and one for COPY FROM PROGRAM activity.

## Reliability

- Level: medium
- Score: 0.65
- Determinism: deterministic
- Independent validation: pending
- Rationale: Baseline contract derived from the reviewed competency mapping. The evidence types and weights are explicit; live harness evidence and analyst-answer moderation are required before marking reviewed.

## Review checklist

- [ ] The competencies match what the exercise actually requires.
- [ ] The competency weights reflect the relative effort and importance.
- [ ] The evidence types can be collected by the platform.
- [ ] The evidence weights sum to 1.0 and include a human-reviewed artifact where needed.
- [ ] The assessment criteria are observable and not a restatement of the topic.
- [ ] No prohibited collection is introduced (keystrokes, mouse movement, exhaustive terminal history).
- [ ] The workbook path resolves to the authored chapter.
- [ ] Record the decision in `competency-contract-overrides.yaml` with `review_status: reviewed` and `reviewed_at: YYYY-MM-DD`.
- [ ] Regenerate the review queue and coverage docs.

Review is a human decision. This packet does not change the contract.
