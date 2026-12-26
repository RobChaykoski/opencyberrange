# OpenSearch, Elastic, and KQL-Style Hunting

**Track:** detection | **Level:** 3 | **Difficulty:** intermediate | **Time:** 180 minutes

## Scenario
A hypothesis says an attacker used encoded PowerShell and tunnelled data over DNS. You have ECS-style documents in `opensearch-events.jsonl` and a Sigma rule. Write KQL-style queries to test the hypothesis and translate one Sigma rule.

## Objective
Write KQL-style queries for process, authentication, DNS, and alert data, translate a Sigma rule into an OpenSearch/Elastic query, and explain index, field, and timestamp assumptions.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet or a real system.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `GET /api/evidence` — the primary evidence endpoint for this exercise.
- `POST /flag` — submit the evidence marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## Tasks
1. Write a query for process events where `process.parent.name: winword.exe` within the last 24 hours; record result count.
2. Write a DNS query for long `dns.question.name` labels and sort by count.
3. Translate the Sigma rule `encoded_powershell.yml` into an OpenSearch query string/DLS form.
4. State index name, timestamp field, and timezone assumptions in the hunt note.

## Hints
- (15m) Check field names from one document before writing queries
- (45m) ECS uses `event.category`, `process.name`, `dns.question.name`
- (90m) A Sigma `selection` maps to a bool `filter` with `match`/`term` clauses, while `condition` maps to `should`/`must`.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: query result, detection rule, triage note, artifact.

Answer these report questions:
- which query yielded the strongest evidence?
- what assumption could make the query miss the event?
- how would you schedule the hunt?

## Defensive takeaway
A query is only as good as its data contract. Record index, timestamp, and field mappings with every hunt so another analyst can reproduce the result.

## Concept check
ECS field cheat sheet; Sigma-to-query translation table; 3-question quiz on index/time assumptions.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
