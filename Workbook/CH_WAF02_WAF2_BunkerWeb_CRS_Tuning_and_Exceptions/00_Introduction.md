# WAF02: WAF2 BunkerWeb CRS Tuning and Exceptions

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `WAF02` — WAF2 BunkerWeb CRS Tuning and Exceptions
    **Prerequisites:** `WAF01` — WAF1 BunkerWeb Edge Baseline and Log Triage
    **Recommended next:** `WAF03` — WAF3 BunkerWeb Edge Incident Triage and Cutover Review
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **BunkerWeb Edge: CRS Tuning and Exceptions** (`web-13-2-bunkerweb-crs-tuning-exceptions`).

The training range promoted its BunkerWeb edge, but learner answer submissions trigger CRS rule 942430 while a real SQL injection probe hits 942100. The learner compares the transactions, picks the narrowest exclusion, and writes the change record.

## Chapter outcomes
- Compare a false-positive and a true-positive ModSecurity CRS transaction.
- Choose a narrow rule-and-target exclusion instead of disabling the rule engine.
- Explain why broad rule exclusions weaken WAF coverage.
- Document a change with its scope, verification, and rollback step.

## Safety and scope
All data, hostnames, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
