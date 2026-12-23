# Contract review: windows-11-10-host-evasion-detection

- Track: **Windows**
- Difficulty: advanced
- Expected duration: 85 minutes
- Review status: `baseline_derived`
- Reviewed at: not reviewed
- Workbook: `wiki/range/winpt/CH_WIN11_AD_Pathway/10_Host_Evasion_Detection/`
- Test steps: 8
- Flag required: yes

## Current competencies

| ID | Name | Weight |
|---|---|---:|
| `FOR-001` | Evidence Handling | 0.4 |
| `FOR-005` | Timeline Analysis | 0.3 |
| `FOR-006` | File Artifact Analysis | 0.2 |
| `FOR-007` | Windows Artifacts | 0.1 |

## Evidence

| Type | Weight | Source | Validation |
|---|---:|---|---|
| flag | 0.35 | `lab.flag` | exact_match |
| validation_step | 0.35 | `platform/tester/manifests/windows-11-10-host-evasion-detection.yaml` | all_steps_pass |
| analyst_answer | 0.2 | `workbook.analysis_questions` | rubric |
| artifact | 0.1 | `submitted_artifact` | rubric |

## Assessment criteria

- Submit the correct flag.
- Pass every automated test step in the lab manifest.
- Build a timeline of at least six events with host, time, source endpoint, and technique.
- Write two detection rules (Sigma or KQL) with a false-positive note and a triage decision.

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
