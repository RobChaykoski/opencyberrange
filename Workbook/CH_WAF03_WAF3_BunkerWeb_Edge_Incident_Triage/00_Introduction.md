# WAF03: WAF3 BunkerWeb Edge Incident Triage and Cutover Review

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `WAF03` — WAF3 BunkerWeb Edge Incident Triage and Cutover Review
    **Prerequisites:** `WAF02` — WAF2 BunkerWeb CRS Tuning and Exceptions
    **Recommended next:** —
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **BunkerWeb Edge: Incident Triage and Cutover Review** (`web-13-3-bunkerweb-edge-incident-triage`).

After blocking mode was enabled, a learner submission was rejected and the alert queue filled with WAF blocks. The learner triages the incident bundle, separates scanner noise, a real attack block, and a learner-impacting false positive, and recommends the narrow next step.

## Chapter outcomes
- Triage WAF block events against a recent configuration change.
- Separate scanner noise, a true attack block, and a learner-impacting false positive.
- Decide between rollback, a narrow exception, and continued enforcement.
- Write an incident note with evidence, decision, and follow-up verification.

## Safety and scope
All data, hostnames, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
