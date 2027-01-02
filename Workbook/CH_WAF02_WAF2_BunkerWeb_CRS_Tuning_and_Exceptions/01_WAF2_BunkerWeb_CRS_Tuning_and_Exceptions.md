# WAF2 - BunkerWeb CRS Tuning and Exceptions

**Track:** web | **Level:** 13 | **Difficulty:** intermediate | **Time:** 75 minutes

## Scenario
The training range promoted its BunkerWeb edge after a baseline review, but learner answer submissions now trigger CRS rule 942430 while a real SQL injection probe hits 942100. Compare the transactions, choose the narrowest exclusion that keeps enforcement for the real attack, and write the change record.

## Objective
Tune a BunkerWeb ModSecurity CRS false positive on learner answer text without disabling rule enforcement, and document the narrow exception and verification.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` - case brief, tasks, and report questions.
- `GET /api/evidence` - the synthetic evidence dossier with a case marker.
- `GET /api/bunkerweb/transactions` - synthetic false-positive and true-positive transactions.
- `GET /api/bunkerweb/exclusions` - exclusion options and review requirements.
- `POST /flag` - submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Compare TX-201 and TX-202 and classify the false positive and the true positive.
2. Review the exclusion options and choose the narrowest one.
3. Explain why disabling the rule engine or removing rule 942430 globally is weaker.
4. Record the exclusion control name as the evidence marker and write the verification and rollback steps.

## Hints
- (5m) `ruleRemoveTargetById` scopes an exclusion to a rule ID and a target; look for it in the exclusion options.
- (25m) TX-201 is a learner answer; TX-202 is a live SQL injection probe against a search route.
- (50m) Disabling SecRuleEngine or removing 942430 globally also drops coverage for real traffic.

## What success looks like
Submit the graded flag on the exercise page and record an analyst finding. Include the false-positive transaction, the narrow exclusion scope, the positive and negative verification tests, and the residual risk.

Answer these report questions:
- Which transaction is the false positive, and how does it differ from the true positive?
- Why is a field-scoped exclusion safer than turning off the rule engine or removing the rule ID everywhere?
- What positive and negative tests would you run after the change?
- What residual risk remains after the exception?

## Defensive takeaway
Tune WAF false positives with the narrowest possible scope: keep the rule engine on, exclude one rule for one argument on one route, and test both the benign flow and the real attack pattern.
