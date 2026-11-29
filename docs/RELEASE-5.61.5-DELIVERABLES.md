# Release 5.61.5 deliverables

Release date: **2026-11-29**  
Tag: `v5.61.5`  
Base: `v5.61.4` (production also receives the 5.61.4 wallpaper)

## Delivered

| Item | Evidence |
|---|---|
| Submit saves first | The notebook persists before `/submit`, so Submit works without Save draft. |
| ATT&CK validation | Bundled MITRE ATT&CK Enterprise catalog (15 tactics, 718 techniques), autocomplete, inline status, server-side rejection of unknown IDs, Navigator button. |
| Notebook guidance | Timeline **Now** button and timestamp format; examples for every field. |
| Notebook links | Workspace tab bar and RangeBox lab dock. |
| Exam mode | 11 confirmed assessments: hints and workbook withheld from learners, staff retain both, notebook required, Exam badge. |
| Email links | Invented addresses render as plain text; web links stay clickable. |
| Contract reviews | 223 reviewed / 0 awaiting, re-attested manifest imported and signed. |
| Curriculum plan | `docs/CURRICULUM-REVISION-PLAN.md` with the 10-lab order and effort. |
| Acceptance gate | `docs/LAB-REVISION-ACCEPTANCE-TESTS.md` with shared gates, per-lab criteria, cross-lab regression, and Definition of Done. |
| Instructor kit | `docs/INSTRUCTOR-IMPLEMENTATION-KIT.md`: delivery models, support ladder, rubrics, hint policy, integrity, accessibility, privacy, and the weekly guide. |
| Learner guide | `docs/LEARNER-COURSE-GUIDE.md`: outcomes, weekly structure, evidence and finding formats, grading, hints, integrity, support, and submission checklist. |
| SWOCTS wallpaper | Kali RangeBox wallpaper plus the fast branding overlay (5.61.4). |

## Verification

- Backend: **712 passed**, 599 skipped locally; DB-backed tests in CI.
- Frontend: **95 passed** across 30 files; build succeeds.
- 223 labs; contracts, outcomes, queue, and NICE mappings current.
- Privacy audit 0; flag exposure 0; links and publication clean.
- Alembic unchanged: `0070_lab_submissions`.
- Supply chain: **155 files**, 223 lab hashes; signed lock verified.

## Deployment step

After the platform deploy, build the branded RangeBox image on each host:

```bash
bash scripts/build-rangebox-branding.sh
```

Running RangeBox containers keep the old wallpaper until relaunched.

## Residual

- The 11 exam labs are policy-only until the topology work enforces hints,
  segmentation, and denied routes.
- Priorities 1-6 of the revision plan need the topology harness; 7-10 need the
  content decisions recorded in the plan.
- RB-06 CSP browser confirmation, RB-08 encryption policy, RB-09 external
  monitor, HS-08 digest pin, and HS-09 Peer Manager still need access.
