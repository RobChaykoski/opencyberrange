# Cohort readiness report template

```markdown
# Final cohort readiness report

- Date (UTC):
- Repository HEAD / branch:
- Current signed release / deployed version:
- Environment tested (dev / staging / production):
- Test accounts (synthetic only, do not include passwords):
- Orchestrator:
- Independent verifier(s):

## Verdict

READY | READY WITH CONDITIONS | NOT READY

## Acceptance gates

| Area | Target | Measured result | Evidence | Status |
|---|---|---|---|---|
| Registration and login | 100% critical scenarios pass | | | |
| Student onboarding | Reach first lab without intervention | | | |
| Lab provisioning | >= 99% success | | | |
| RangeBox-first access | Works without VPN | | | |
| Lab resets | 100% baseline | | | |
| Assessment | Evidence/records persist | | | |
| Instructor workflows | Critical scenarios pass | | | |
| Role isolation | No unauthorized access | | | |
| Recovery | Recover or fail safely | | | |
| Accessibility | No critical WCAG 2.2 AA barriers | | | |
| Security | Zero open critical/high findings | | | |
| Release stability | Zero open P0 defects | | | |

Targets are proposed gates, not measured claims.

## Open findings

### P0 blockers

- ID - title - role/workflow - evidence - owner - status

### P1 major

- ...

### P2 / P3

- summary count and notable items

## Verified fixes and regression tests

| Finding | Fix | Validation test | Independent verifier | Status |
|---|---|---|---|---|

## Human sign-offs still required

- Competency contract reviews:
- Question bank reviews:
- Release/deployment approval:
- Other institutional approvals:

## Risks, limitations, and not verified

- What could not be tested and why
- Residual risks accepted by owner
- Environment limitations (images, capacity, network)

## Recommendation

- Go / no-go statement
- Required actions before cohort start
- Freeze/rollback notes
```
