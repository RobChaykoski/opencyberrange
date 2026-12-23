# Contract review: identity-2-2-managed-identity-to-runcommand

- Track: **Identity**
- Difficulty: advanced
- Expected duration: 80 minutes
- Review status: `baseline_derived`
- Reviewed at: not reviewed
- Workbook: `wiki/range/identity/CH_IAM01_Identity_And_Access/06_Managed_Identity_To_RunCommand/`
- Test steps: 9
- Flag required: yes

## Current competencies

| ID | Name | Weight |
|---|---|---:|
| `WIN-009` | Active Directory Fundamentals | 0.4 |
| `WIN-012` | Authentication Concepts | 0.3 |
| `WIN-013` | Kerberos Fundamentals | 0.2 |
| `WEB-007` | Authentication Security | 0.1 |

## Evidence

| Type | Weight | Source | Validation |
|---|---:|---|---|
| flag | 0.35 | `lab.flag` | exact_match |
| validation_step | 0.35 | `platform/tester/manifests/identity-2-2-managed-identity-to-runcommand.yaml` | all_steps_pass |
| analyst_answer | 0.2 | `workbook.analysis_questions` | rubric |
| artifact | 0.1 | `submitted_artifact` | rubric |

## Assessment criteria

- Submit the correct flag.
- Pass every automated test step in the lab manifest.
- Write an incident timeline from the metadata token request through the Run Command execution.
- Write one detection query for Key Vault secret access by a VM identity and one for Azure Run Command or extension writes.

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
