# Release 5.62.0 deliverables

Release date: **2026-11-29**  
Tag: `v5.62.0`  
Base: `v5.61.5`

This is the **6.5 milestone plus the first Release 7 slice**, shipped on the 5.x
line because Release 6.0 remains incomplete.

## Delivered

| Item | Evidence |
|---|---|
| Evidence provenance (6.5.1) | `evidence_records` gains course, purpose, sensitivity, retention policy, destination, and data mode; `course_data_contracts` and `learner_consents`; migration `0071` |
| Consent API (6.5.2) | Publish a contract, read it, choose a supported mode, withdraw a purpose; consent events reuse the existing audit |
| Artifact retention (6.5.3) | Due-date resolution, legal hold, dry-run/apply disposal with `RetentionRun` |
| Research approvals (6.5.4) | `research_requests` and `research_approvals`; per-course institutional and per-learner approval; clean-room defaults; migration `0072` |
| Journey contract (7.1) | `journey` schema, artifact/state registry, campaign manifest, CI validator, first three labs connected |
| Curriculum documents | Revision plan, acceptance tests, instructor kit, learner guide, connected-journey design |

## Verification

- Backend: **749 passed**, 599 skipped locally; DB-backed tests in CI.
- Frontend: 95 passed; build succeeds.
- 223 labs; schema, journeys, topology, counts, privacy, flag exposure, data
  dictionary, links, and publication clean.
- Alembic: single head **`0072_research_requests`**.
- Supply chain: **161 files**, 223 lab hashes; signed lock verified.

## Deployment step

Migrations `0071` and `0072` apply on deploy. After the deploy, re-attest the
three labs whose content changed with the journey block:

- `linux-1-1-ssh-service-detection`
- `linux-1-5-nse-script-enumeration`
- `linux-2-1-ssh-basic-login`

## Residual

- No 6.5 UI yet for the contract/consent screens; the API is live.
- Research clean-room runtime is deferred to 6.6; 6.5 enforces approvals, fields,
  and the no-row-level-export rule.
- Campaign state (7.2) and tickets/capacity (7.3) are the next slices.
- Topology enforcement for the six assessment labs is still contract-only.
