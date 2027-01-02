# WAF3 - BunkerWeb Edge Incident Triage and Cutover Review

**Track:** web | **Level:** 13 | **Difficulty:** intermediate | **Time:** 90 minutes

## Scenario
The range owner enabled blocking mode on the BunkerWeb edge after a short baseline. During the next class a learner submission is rejected and the alert queue fills with WAF blocks. Review the incident bundle and change log, identify the learner-impacting false positive and the genuine attack that was blocked, and recommend the narrow next step.

## Objective
Triage a BunkerWeb edge incident after a change promoted blocking mode, separate a false positive, scanner noise, and a real attack block, and write the cutover decision.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` - case brief, tasks, and report questions.
- `GET /api/evidence` - the synthetic evidence dossier with a case marker.
- `GET /api/bunkerweb/incidents/latest` - incident summary and events.
- `GET /api/bunkerweb/audit-log` - recent edge change records.
- `GET /api/bunkerweb/cutover-plan` - response options and verification checklist.
- `POST /flag` - submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Read the incident summary and change log; note when blocking mode was enabled.
2. Classify TX-203, TX-204, and TX-205 as scanner noise, true-positive attack, or learner-impacting false positive.
3. Recommend the narrow next step and explain why a full rollback or shutdown is not proportionate.
4. Record the false-positive transaction ID as the evidence marker and write the incident note with verification and follow-up monitoring.

## Hints
- (5m) Start with the incident summary and the change log; note when blocking mode was enabled.
- (25m) TX-205 is a learner answer rejected by 942430; compare it with TX-204 on the search route.
- (55m) The recommended next step is a narrow exception, not turning the rule engine off.

## What success looks like
Submit the graded flag on the exercise page and record an analyst finding. Include the timeline, the false-positive transaction, the true-positive attack block, the recommended change, the verification steps, and the monitoring follow-up.

Answer these report questions:
- Which transaction is the learner-impacting false positive, and what evidence links it to the recent change?
- Which event is a true positive that should stay blocked?
- Why is a narrow exception preferable to disabling the WAF or rolling back the whole policy?
- What monitoring would you add after the change?

## Defensive takeaway
Correlate WAF blocks with change records, keep genuine attack rules enforced, and fix a scoped false positive with a narrow exception rather than a blanket rollback or rule-engine shutdown.
