# Feedback triage template

Use one row per coded theme. Keep all participant identifiers pseudonymous and
aggregate; never include names, emails, or IDs.

```yaml
theme_id: T-001
role: student
phase: first-lab-launch
theme: Launch confirmation is easy to miss
frequency: 4 of 8 participants
severity: P1
classification: verified-defect   # verified-defect | suspected | preference | environment
observed_evidence:
  - timing sheet median time to first lab
  - linked finding ID / screenshot / log
representative_quote: "Anonymized or paraphrased quote"
root_cause: Button label and disabled state do not explain why launch is blocked
recommended_correction: Show inline reason and enable state near primary action
validation_test: Playwright fresh-student launch check
disposition: open   # open | fixed | verified | deferred | accepted-risk
owner: unassigned
```

## Synthesis checklist

- [ ] Themes are deduplicated by root cause, not by wording.
- [ ] Every P0/P1 theme links to verified runtime evidence. If not, mark
      suspected and say what test confirms it.
- [ ] Tasks success, time to first lab, provisioning failures, and assistance
      requests are reported with n and spread.
- [ ] Privacy: no participant identifiers, no unconsented recordings/telemetry,
      no small-cell re-identification.
- [ ] Recommended fixes are minimal and do not add unrelated features.
- [ ] Each critical fix has a validation test and independent verification.
