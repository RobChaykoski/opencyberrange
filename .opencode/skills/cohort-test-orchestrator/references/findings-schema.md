# Finding schema

Every specialist emits findings in this shape. Use JSON or YAML when a machine
aggregator is needed; use the same fields in markdown reports.

```yaml
id: P0-001
severity: P0            # P0 blocker | P1 major | P2 minor | P3 polish
status: verified        # verified | suspected
role: student           # student | instructor | institution_admin | admin | operator
workflow: first-lab-launch
area: rangebox
title: Short one-line defect statement
repro_steps:
  - Step 1 with exact URL, account type, command, or click path
  - Step 2
expected: What should happen
actual: What happened instead, including exact error/status/observed state
evidence:
  - command or request and relevant output excerpt
  - artifact path (screenshot, JSON result, log line)
files:
  - platform/backend/app/services/docker_manager.py:4340
recommended_correction: Minimal, safe correction; no unrelated features
validation_test: Exact regression command or test case that proves the fix
disposition: open      # open | fixed | verified | deferred | accepted-risk
owner: unassigned
```

## Severity definitions

| Severity | Meaning | Cohort action |
|---|---|---|
| P0 | Release blocker: a critical workflow cannot be completed, data/records can be corrupted, cross-role/cross-tenant access is possible, or a critical security/accessibility barrier exists | Stop release; fix and independently verify before cohort |
| P1 | Major: workflow works with significant friction or risk of learner/instructor failure, misleading feedback, or missing essential state | Fix before cohort or document explicit acceptance |
| P2 | Minor: friction, ambiguity, drift, or usability polish with a workaround | Fix if cheap; otherwise record |
| P3 | Polish / suggestion with no significant impact | Backlog only |

## Evidence rules

- A finding is **verified** only when reproduced against the running platform or
  repository test with captured evidence.
- Suspected findings must say what test or observation would confirm them.
- Link exact file/line references where known; use runtime evidence for deployed
  behaviour.
- Never include real learner PII, credentials, session tokens, lab flags, or
  secrets in evidence. Use synthetic accounts and redact tokens.
- A validation test is required for every P0/P1 correction. It must fail before
  the fix and pass after it.
- The implementer cannot mark their own P0/P1 fix `verified`; independent
  verification is required.
