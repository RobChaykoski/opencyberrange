# Release 5.61.1 deliverables

Release date: **2026-11-29**  
Tag: `v5.61.1`  
Base: `v5.61.0`

## Delivered

| Item | Evidence |
|---|---|
| Lab launch crash fixed | `labs.py` derived the session flag from `lab.flag`, a column removed from the model; every lab with a flag-render plan raised `AttributeError` and surfaced as a failed start. Now uses the static flag cached in the render plan. Two regression tests. |
| Subject-matter reviews imported | **223 signed reviews** exported from production with the tenant-scoped RLS fix; `docs/competency-reviews.lock.json` and a detached signature. |
| Contract coverage | **223 reviewed, 0 baseline-derived**; review queue **0 awaiting**; quality card reads 100% after deploy. |
| Hash gate fixed | `contract_snapshot()` now normalises reliability values exactly as the review service does, so a numeric `score` no longer makes every signed contract fail the offline gate. Overrides coerce numeric values back for the generator. |
| NICE mapping | Status-code lab mapped; **223/223** with 0 provisional. |
| Answer-key hints | Removed from the capstone, both midterms, the practice final, the SUID maze, and eight guided labs (#122, #123, #125). |
| ATT&CK and timings | Suricata T1190/T1059; Meridian and CryptoVault T1552; S7comm 60 min; SSH login 20; Meridian 90. |
| Topology contract | `scripts/check-lab-topology.py`, CI gate, and `docs/TOPOLOGY-ENFORCEMENT-REPORT.md` (**25 claims, 0 enforced**). Mechanism verified on development with real lab images. |
| Counts | Production 223, development 232; public 176; workbook 211. |

## Verification

- Backend: **704 passed, 599 skipped** locally; DB-backed tests run in CI.
- Frontend: 87 tests; build succeeds.
- Contracts, outcomes, review queue, and NICE mappings current.
- Privacy audit 0; flag exposure 0; link and publication checks clean.
- Alembic unchanged: `0070_lab_submissions`.
- Supply chain: 146 files, 223 lab hashes; signed lock verified.

## Residual

- **17 labs changed after sign-off** (hints and timings) and will show as `stale`; re-attest in the review UI. Listed in `docs/COMPETENCY-REVIEW-GUIDE.md`.
- The review gate is not yet a CI step; it runs in the release checklist.
- Topology enforcement is contract-only; the six pivot labs are still flat at runtime.
- RB-06 CSP flip, RB-08 encryption policy, RB-09 external monitor, HS-08 digest pin, and HS-09 Peer Manager still need host or account access.
