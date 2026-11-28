# Release 5.61.0 deliverables

Release date: **2026-11-28**  
Tag: `v5.61.0`  
Base: `v5.60.0`

## Delivered

| Item | Evidence |
|---|---|
| Evidence notebook submission object | `lab_submissions` model + migration `0070`; learner GET/PUT/submit; required sections from `evidence_required` / `analyst_finding_required` |
| Instructor grading | `GET /api/admin/labs/{id}/submissions`, `POST /api/admin/submissions/{id}/grade`; course-scoped, regrade audited, 404 on out-of-scope grade |
| Learner notebook UI | `/labs/:id/submission`: notebook, timeline, findings, detection, ATT&CK mapping, save/submit, score/feedback |
| Instructor queue UI | `/instructor/submissions/:id`: queue, rubric, score, feedback, verdict override |
| Requirements endpoint | `GET /api/labs/{id}/submission/requirements` returns sections and prompts without creating a row |
| Status-code trust lab | `web-2-1-http-status-trust`: header-trust 403, routing 404/405, a real 403 decoy; nine harness checks |
| Lab-count gate | `scripts/check-lab-counts.py`; tests compare sources instead of pinned counts |
| Host-script fixes | Database dump in deploy backups and `--list-backups`; opt-in `--canary`; egress `--audit`; log rotation; non-fatal systemd write; installer `--check-secrets` |
| Backup and ops | Backup GPG is fail-closed and rejects non-encrypting recipients; TLS expiry check and runbook; dead-man heartbeat and monitoring runbook |
| Wiki CSP gate | 14 inline-script hashes committed; CI fails on drift (CSP flip still pending) |

## Verification

- Backend pytest: **695 passed, 599 skipped** locally (DB-backed tests run in CI).
- Frontend: **28 files, 87 tests passed**; build succeeds.
- Labs: **223 definitions**, 176 public / 47 course-scoped; manifests and outcomes current.
- Privacy audit: 0 findings across 49 router/service files.
- Flag exposure: 0 leaked answers; 73 static labs remain.
- Alembic: single head `0070_lab_submissions`.
- API manual and OpenAPI: 500 paths, 559 operations.
- Supply chain: 145 files and 223 lab hashes; signed lock verified.
- Links and publication audit clean.

## Residual risks

- The submission UI is English-only; the i18n baseline grew by ~104 strings.
- `lab_submissions` has no tenant column; grading scope is enforced in the route, not RLS.
- Platform-enforced lab networks are decided but not implemented; the six labs whose stories require pivots still allow direct access.
- 198 competency contracts remain baseline-derived pending subject-matter review.
- RB-06 CSP flip, RB-08 host-volume encryption, RB-09 external monitor, HS-08 digest pin, and HS-09 Peer Manager user still need host or account access.
