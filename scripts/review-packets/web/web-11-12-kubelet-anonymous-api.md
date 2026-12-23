# Contract review: web-11-12-kubelet-anonymous-api

- Track: **Web**
- Difficulty: advanced
- Expected duration: 90 minutes
- Review status: `baseline_derived`
- Reviewed at: not reviewed
- Workbook: `wiki/range/webpt/CH_WEB11_AppSec_Pathway/12_Kubelet_Anonymous_API/`
- Test steps: 8
- Flag required: yes

## Current competencies

| ID | Name | Weight |
|---|---|---:|
| `WEB-001` | HTML Fundamentals | 0.4 |
| `WEB-005` | HTTP Methods | 0.3 |
| `WEB-009` | Input Validation | 0.2 |
| `WEB-019` | OWASP Top 10 Mapping | 0.1 |

## Evidence

| Type | Weight | Source | Validation |
|---|---:|---|---|
| flag | 0.35 | `lab.flag` | exact_match |
| validation_step | 0.35 | `platform/tester/manifests/web-11-12-kubelet-anonymous-api.yaml` | all_steps_pass |
| analyst_answer | 0.2 | `workbook.analysis_questions` | rubric |
| artifact | 0.1 | `submitted_artifact` | rubric |

## Assessment criteria

- Submit the correct flag.
- Pass every automated test step in the lab manifest.
- Write an incident note tracing the path from anonymous kubelet access to the payments secret.
- Write one detection rule for kubelet run requests and one for service-account secret enumeration.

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
