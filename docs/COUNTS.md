# Lab and content counts

Different parts of the repository count different things. Use these definitions
when updating the README, release notes, or a deployment record.

| Count | Value | Source |
|---|---:|---|
| Lab definitions | **317** | every `platform/labs/**/lab.yaml` |
| Unique lab slugs | **317** | directory name of each `lab.yaml` |
| Tester manifests | **317** | `platform/tester/manifests/*.yaml` |
| Competency contracts | **317** | `platform/backend/app/data/competency-contracts.yaml` |
| Labs with a workbook link | **306** | non-empty `workbook:` in `lab.yaml` |
| Labs without a workbook link | **11** | remaining `lab.yaml` files |
| Registered labs (production) | **312** | `labs` table after discovery (verified 28 December 2026) |
| Registered labs (development) | **321** | `labs` table; development keeps extra test rows (verified 28 December 2026) |
| Public catalogue labs | **269** | `visibility = 'public'`; what a student sees before course enrolment |
| Course-scoped labs | **47** | `visibility = 'course'`; visible only inside an assigned course |
| Draft labs | **1** | `visibility = 'draft'`; not visible to learners |
| Tracks | **20** | track folders under `platform/labs` |

The badge and headline should use **317 lab definitions** and, when referring
to workbook coverage, **306 workbook-mapped labs**. A deployment record should
state the registered count for that host; production is still **312** and
development **321** as of the last 28 December 2026 discovery (the ready-lab
pack before discovery was 223 and 232). The January 2027 integration pass added
five lab definitions (three BunkerWeb WAF labs `web-13-1..3` and two AD labs
`windows-11-11-ad-trust-sidhistory` and `windows-11-12-ad-gpo-persistence`) that
are not yet registered on the hosts until the next lab discovery and deploy.
Post-`5.65.95` discovery created 82 labs and updated 230 on production
(validation 312 ok / 0 warnings / 0 errors); refresh the counts from the host
after each discovery run.

The student dashboard and exercise catalogue show **269 public exercises**,
because 47 of the 317 are course-scoped and 1 is draft. Do not treat the 269
total as a missing-content bug; confirm the public/course split before changing
the count. On 28 December 2026 the production and development `labs` rows were
reconciled with `lab.yaml` so the five `osint-2-*` safety-scoped labs are
`course` on both hosts (production now 264 public / 47 course / 1 draft before
the January 2027 definitions; the development database has 321 rows including 9
extra draft test rows). The January 2027 integration pass adds five new
public labs, three in the Web track (`web-13-1-bunkerweb-edge-baseline-tuning`,
`web-13-2-bunkerweb-crs-tuning-exceptions`,
`web-13-3-bunkerweb-edge-incident-triage`) and two in the Windows track
(`windows-11-11-ad-trust-sidhistory`, `windows-11-12-ad-gpo-persistence`).


The 5.17.2 wave added 19 pathway labs: 9 Active Directory exercises
(`windows-11-*`) and 10 modern application-security exercises (`web-11-*`).
The November 2026 wave added the course-visible Arkime and ZAP labs. The
Software Security track now includes the four `software-security-3-*` Karate
API-testing labs. The December 2026 wave added six labs referenced to the
ARTEX detection report (see `docs/ARTEX-DETECTION-COVERAGE.md`):
`web-3-4-postgres-injection-to-rce`, `web-3-5-webshell-upload-filter-bypass`,
`web-11-12-kubelet-anonymous-api`, `identity-2-2-managed-identity-to-runcommand`,
`identity-2-3-entra-app-secrets-pim`, and
`windows-11-10-host-evasion-detection`. The older Cloud IAM placeholder is
superseded by the two identity-2-* labs.

The ready-labs content pack from December 2026 added 82 labs across detection,
non-terrestrial systems, identity, vulnerability management, security
operations, platform engineering, network engineering, cyber-physical security,
AI agentic skills, API security, and DNS/email integrity. All 82 are wired into
the catalogue, manifests, contracts, workbook, and quizzes or chapter concept
checks. Every one has a workbook page, learning outcomes, assessment criteria,
evidence requirements, ATT&CK mappings, and tools metadata; 77 declare
prerequisite lab slugs (the five first-level labs of new tracks intentionally
have none). Verified 28 December 2026: `lint_labs`, `validate-lab.py --all`
(312 labs, 0 errors / 0 warnings), `lab_harness.py --validate-all` (312
manifests), `lab_qa.py --static` (`PASS with warnings`, 15 known non-blocking
warnings), `check-quiz-banks.py --check` (41 valid banks), and
`generate-workbook-coverage.py --check` all pass.

## Curriculum-manifest state

`curriculum-manifest.yaml` is the source for the generated README inventory and
`Workbook/CURRICULUM.md`. The four Karate labs are declared under `SWSEC02`,
which follows `SWSEC01` and recommends `MAL01` next. Every integrated
ready-lab chapter is published with its workbook page; planned roadmap
chapters, if any, are intentional and are not counted as lab definitions.
`python scripts/generate-curriculum-docs.py --check` must pass before a release.
The lab counts above come from `lab.yaml`, not the manifest.

## Historical snapshots

Older records such as "191 labs" (5.17.1), "179 labs" (Release 4), or "160 labs"
are historical snapshots, not current counts. Do not copy them into a current
release claim without checking the tree.

## Regenerate the workbook coverage

```bash
python scripts/generate-workbook-coverage.py
```

This writes `Workbook/COVERAGE.md` with the per-track workbook count.
