# Release 6 scope: competency, evidence, scale, and federation

Status: **Release 6.0 in progress**. The evidence ledger foundation is
implemented; the remaining 6.0 blocker is subject-matter review of the 82
December 2026 ready-lab contracts. Capstone completion, the six instructor
dashboards, HA, federation, AI, and localization remain. This page is the scope
contract for the release; the signed tag and [`versions.yaml`](../versions.yaml)
remain the source of truth for the current release.

## Release 6 goal

**Completion means demonstrated competency.** Every published lab's completion is
backed by a reviewed competency contract and a record a human can defend — and
the curriculum matches the labs it runs on.

| # | Outcome | Measure |
|---|---|---|
| 1 | Evidence everywhere | Every public lab either sets `analyst_finding_required: true` or is listed in a reviewed opt-out with a reason |
| 2 | Flagged is not assessed | UI, gradebook and exports show both; a course can require *assessed*; Cyber DNA counts only graded evidence at or above the threshold |
| 3 | Curriculum is true | Every lab contract reviewed; content gates green; every lab changed this cycle runtime-verified on production |
| 4 | Pilot measured | Of learners who earn the flag on the pilot labs, at least 60% submit the evidence notebook; median time to first working lab 15 minutes or less |
| 5 | No regressions | All gates green at tag, signed supply-chain lock, rollback tags on production |

State on 2 January 2027 (5.65.105): 319 labs and **230 of 319 contracts
reviewed**. Recovery-code-used notifications are implemented (5.65.96).
The 82 ready-lab contracts added by the December 2026 pack plus the seven
January 2027 integration labs are explicitly mapped and baseline-derived
pending SME attestation; the earlier 230 contracts remain reviewed.
`audit-release6-coverage.py` reports `Foundation (6.0): NOT READY` solely
because those 89 reviews are pending; there are no structural mapping gaps. See
[ARTEX detection coverage](ARTEX-DETECTION-COVERAGE.md). **Outcome 1 remains
complete:** every lab is classified in
[EVIDENCE-NOTEBOOK-COVERAGE.md](EVIDENCE-NOTEBOOK-COVERAGE.md) — **147 opt-in**
labs set `analyst_finding_required: true` and require the evidence notebook
(including all 82 ready-lab labs and seven January 2027 integration labs), and
**172 reviewed opt-out** labs are listed
with a reason in `platform/backend/app/data/evidence-notebook-opt-outs.yaml`. Earlier in the campaign, eight labs whose existing assessment criteria already required a non-flag answer (Beginning
Cybersecurity CyberChef Base64, MFA and Lost Phone, DevFest portal; Identity
OAuth/OIDC, Non-Human Identity, Identity Lifecycle; OSINT Public Profile and
Noise in the Nest) were moved into the opt-in set in this review. The Career
GPS 2D charts (position, route, transfer) and the opt-in, lazily loaded 3D
constellation are implemented in the learner profile on the navigation
contract v1.2, together with additive evidence tiers and freshness bands.
Capstone
Builder, instructor dashboards, HA/Kubernetes, federation, AI Mentor and the
French UI are **non-goals for this release**; they stay in the 6.1–6.5 train
below.

## 6.5 merge

Long-term evidence retention is a **6.x increment**, not Release 7. It gives the
organization its memory - provenance, verification, sensitivity, retention, and
destination for every accepted artifact - and Release 7's journeys and tickets
build on it. Design and definition of done:
[Release 6.5 evidence retention](RELEASE-6.5-EVIDENCE-RETENTION.md) and the
per-course [course data contract and consent](COURSE-DATA-CONTRACT.md).

Release 5 proved the teaching loop; the current catalogue has 319 labs, a
competency contract for every lab, deterministic flag scoring, Cyber DNA v3,
and a single-host deployment that two campuses can run. Release 6 makes that loop **institution-grade**. It turns
the competency model into the authoritative vocabulary, makes evidence a
first-class object instead of a by-product of completion, generates capstones
from competencies, gives instructors cohort-level decisions, and adds the
deployment and federation shapes a university needs.

The order is deliberate. Competency definitions come before evidence, evidence
comes before analytics and AI, and federation comes only after the definitions
and bundles are versioned and signed.

## Design rules

- **Competency before AI.** Every object maps to a competency before any model
  is allowed to reason about it. Without that, Cyber DNA becomes subjective.
- **Evidence before completion.** A completion is an activity signal. Evidence
  is a demonstrated capability with a rubric, an artifact, and a provenance
  record.
- **Deterministic where possible.** Flags, validation steps, and rubric totals
  are deterministic. AI explains and recommends; it does not grade.
- **Human in the loop.** Instructors review evidence, approve capstone results,
  and remain the final authority for grades.
- **Local-first, privacy-first.** Federation exchanges definitions and content,
  never learner records. Analytics are aggregate. AI runs against local data or
  an approved gateway with no PII.
- **Constructive alignment.** Objectives, labs, assessments, and deliverables
  are generated from the same competency set and validated against each other.
- **Inclusive by default.** WCAG 2.2 AA, under-18 exclusions, and no public
  ranking of individual learners.
- **No forced migration.** The single-host Compose profile remains supported.
  HA and Kubernetes are an additional deployment profile, not a replacement.

## Language and localization

Release 5.36 ships **English-only UI chrome** with the backlog made visible and
gated: a bare-string baseline in CI and stable `X-Error-Code` headers on
migrated endpoints. It does not claim the UI is translated.

Release 6 adds the localization wave:

- **UI chrome:** extract Vue strings to namespaced locale catalogues, add
  French, and resolve locale from stored preference -> `Accept-Language` -> `en`.
- **Formatting:** use `Intl` date, number, and relative-time formatting with the
  resolved locale.
- **Email and PDF:** resolve the recipient's locale and translate the small
  server-side catalogue. Keep `detail` human-readable; add `X-Error-Code` for
  the client.
- **Course content:** build one MkDocs locale at a time (`mkdocs-fr-*.yml`) into
  separate wiki paths. Curriculum prose stays in the authored workbook, never in
  UI locale JSON. `curriculum-glossary.yaml` is the terminology seed.
- **RTL groundwork:** prefer CSS logical properties over `left`/`right` before a
  right-to-left locale is requested.

See [Language and localization](LANGUAGE-AND-LOCALIZATION.md) and
[API error codes](API-ERROR-CODES.md).

## What already exists

Release 6 builds on shipped pieces; it is not a blank page.

| Foundation | Current state |
|---|---|
| Competency taxonomy | 246 competencies in 16 domains (`app/data/competency-taxonomy.yaml`) |
| Lab contracts | 319 labs mapped; **230 reviewed**, **89 baseline derived awaiting SME review** |
| Scoring model | Five dimensions: knowledge 20%, execution 30%, troubleshooting 20%, documentation 15%, communication 15% |
| Rubric registry | Three versioned rubrics: blue-team timeline, vulnerability report, capstone brief (`app/data/rubrics/`) |
| Pathways | 13 curriculum roles, including SOC Analyst, Incident Responder, and Detection Engineer |
| Evidence | Flag attempts, lab completions, quiz attempts, workbook answers, learner snapshots, review requests, and the append-only evidence ledger (records, competency links, reviews) |
| Cyber DNA | Evidence ledger, eight-axis radar, six traits, gated affinity, immutable snapshots |
| Analytics | Last-7-day activity, course health, exercise diagnostics, programme reports, signed exports |
| Credentials | Open Badges 3.0 scope and level certificates |
| Operations | Scheduler leader election, signed supply chain, backup and restore drills |

The gap is not invention. It is **completeness, versioning, and a shared evidence
model** across those pieces.

## Authentication hardening (6.0)

The MFA baseline is already strong: encrypted TOTP secrets, Argon2id recovery
codes, single-use consumption under a row lock, a separate MFA lockout, and
reauthentication on high-impact actions. Release 6 adds:

- **Passkeys / WebAuthn** as the promoted phishing-resistant factor, with TOTP
  retained as a fallback. Security keys for administrators; synced passkeys for
  learners.
- **Mandatory MFA for privileged roles**, enforced before the first privileged
  session rather than relying on voluntary enrollment.
- **Recovery-code notification**: a used recovery code now emails the account
  holder a security notice with the remaining count and a link to Profile →
  Security & privacy to generate a new set. The toggle
  `notify_recovery_code_used` and `mail_template_recovery_code_used_*` templates
  are configurable; codes are never emailed.
- **No SMS or email OTP.** They lower assurance and reintroduce phishing; TOTP
  remains the floor, passkeys the target.

## Current status

Earlier 6.0 items (learner-visible rule, coverage shape, cohort-scale proof, and
authentication hardening) are closed; the remaining work is the 89 pending contract
reviews (82 ready-lab plus seven January 2027 integration labs) and the 6.0
release rehearsal.

| Area | State | What remains |
|---|---|---|
| Evidence Engine (6.0) | **Shipped** | Records, competency links, rubrics, reviews, appeals, flag/quiz adapters, workbook answers, replay-safe provenance |
| Rubric registry | **Shipped** | Five versioned rubrics, including the capstone brief |
| Evidence analytics (6.0) | **Shipped** | Status totals, backlog age, strongest/weakest competencies, documentation coverage, confidence trend, programme effectiveness, small-cohort suppression |
| Competency contracts | **In progress** | 319 labs mapped: 230 reviewed, **89 baseline-derived awaiting SME review** (`audit-release6-coverage.py` reports Foundation 6.0 NOT READY on those 89 pending reviews). Keep attestations current when a lab changes |
| Coverage gate for every object | **Structurally complete** | 319 labs, 11 quiz pathways, 13 role-profile capstones, and 103 level badges map cleanly; audit reports 0 structural gaps (missing contracts, missing/unknown competencies, bad weights, unmapped quiz pathways all 0). Full readiness waits on the 89 contract reviews; badges are derived from the lab contracts and gated in CI |
| Learner-visible score gate | **Complete** | DNA, portfolio, readiness, competency views, analytics PDFs, and the portfolio export show unmeasured rather than zero. The transcript PDF now renders a Competency Evidence section where missing scores read **Not measured** and provisional scores are labelled; competency evidence is included only when advanced DNA insights are enabled and `cyber_dna` consent is on |
| Authentication hardening (6.0) | **Shipped** | Mandatory MFA for local `admin`/`instructor` sessions, opt-in passkeys (WebAuthn) with policy integration, recovery codes exposed in Profile with download and acknowledgement, and recovery-code-used email notices with a prompt to generate a new set. SSO MFA stays with the identity provider. See [Authentication hardening](AUTH-HARDENING-6.0.md) |
| Capstone Builder (6.1) | **Partial** | Deterministic planner, saved plans, versioning, approval gate, instructor API, `/capstone-builder` editor UI, and Markdown/PDF exports exist; publication to a course and LMS packaging remain |
| Career GPS navigation contract (6.1) | **Shipped, post-5.65.15** | `GET /api/navigation/position` and `/route/{role_id}`: position, ranked destinations, territory, ordered gaps with one lab each, and a four-factor pivot. Consent-gated on `cyber_gps`. See [Navigation contract](NAVIGATION-CONTRACT.md) |
| Career GPS charts (6.1) | **Shipped** | Position map, route chart, and transfer chart render on the navigation contract v1.2; the opt-in, lazily loaded 3D constellation ships with keyboard controls, reduced-motion handling, and an accessible list view; evidence tiers and freshness bands are exposed on position and route |
| Six instructor dashboards (6.1) | **Not started** | Definitions exist; the evidence operations summary is not the class-competency dashboard |
| HA and Kubernetes (6.2) | **Not started** | Single-host Compose remains the reference; no HA control plane or lab node pool |
| Monitoring (6.2) | **Partial** | The external dashboard exists; the dead-man switch and lab-host agents are blocked on access and a ping URL |
| Federation (6.3) | **Design only** | No signed bundles, import preview, trust registry, or boundary test |
| AI Mentor (6.4) | **Design only** | No grounded mentor, citation harness, or evaluation |
| Localization (6.5) | **Groundwork only** | Bare-string baseline and `X-Error-Code`; no locale catalogue or French UI |

### Critical path to 6.0

1. **Review the 89 pending contracts.** The earlier 230 contracts are
   reviewed and the campaign for them is closed; the 82 December 2026
   ready-lab contracts and seven January 2027 integration labs need
   subject-matter review in track-sized batches.
   Workflow: [Competency contract review guide](COMPETENCY-REVIEW-GUIDE.md);
   queue: [review queue](COMPETENCY-REVIEW-QUEUE.md). When a reviewed lab
   changes, re-attest it rather than re-running the campaign.
2. **Coverage shape (structurally resolved).** `python
   scripts/audit-release6-coverage.py --fail-on-gaps` reports 0 structural
   gaps; the 13 role-profile capstones map to their critical competencies
   through the reviewed role file and Capstone Builder, and all 103 level
   badges have explicit competency lists in
   `platform/backend/app/data/badge-competencies.yaml`, derived from the lab
   contracts and checked by `scripts/generate-badge-competencies.py --check`.
   `--require-reviewed` and `Foundation (6.0)` remain red until the 82 reviews
   are recorded.
3. **Learner-visible rule (closed).** The portfolio export says *Not measured*,
   analytics PDFs print a dash for a zero denominator with a legend, and the
   transcript PDF now renders competency evidence with **Not measured** for
   missing scores and provisional labels for partial evidence (consent and
   feature-gated). Keep the regression tests in
   `tests/test_unmeasured_exports.py` as exports change.
4. **Prove analytics at cohort scale.** Done 10 December 2026:
   `scripts/analytics-scale-proof.py` seeded 200 learners into a scratch
   PostgreSQL database and timed the six dashboards. All six were under the 2 s
   p95 budget (course competency the slowest at 1.49 s), and the cohort reported
   `available` rather than suppressed. The seeded cohort is a lower bound — one
   lab and one completion per learner — so re-run the proof as evidence rows
   accumulate. Numbers and the caveat are in
   [Instructor analytics](INSTRUCTOR-ANALYTICS.md#scale-proof-10-december-2026).
5. **Rehearse the 6.0 migration and release.** Signed tag, supply-chain lock,
   restore drill, manual, and a clean-install check. The step-by-step runbook
   is [`RELEASE-6.0-REHEARSAL.md`](RELEASE-6.0-REHEARSAL.md).

The remaining pillars are sequential: capstone and dashboards (6.1), then HA
(6.2), federation (6.3), the AI Mentor (6.4), and localization (6.5). Do not
start federation before the competency and rubric versions are stable.

## Career GPS charts (6.1)

The navigation contract ships the numbers; the charts are the release-6 surface
that makes them navigable. Four views, in build order, all fed by
[`NAVIGATION-CONTRACT.md`](NAVIGATION-CONTRACT.md):

| View | Shows | Renderer |
|---|---|---|
| Position map | Where the learner is: held competencies, territory counts (known / adjacent / unknown), anchor role | 2D, existing ECharts chunk |
| Route chart | The ordered gaps to one destination, each with its lab and cost, plus the duration band | 2D, existing ECharts chunk |
| Transfer chart | What carries over on a pivot, what is banked, and what remains — the "nothing is wasted" view | 2D, existing ECharts chunk |
| Constellation | The full graph: competencies as nodes, roles as coordinates, the learner's position highlighted | 3D, opt-in and lazily imported |

Rules the charts must keep:

- **2D first.** The three 2D views ship on the ECharts chunk the app already
  code-splits. No new dependency, no entry-bundle growth.
- **3D is opt-in and lazy.** `3d-force-graph` pulls in three.js (~600 KB
  gzipped). It loads only when the learner opens the constellation, carries a
  bundle-size gate in CI, and has a reduced-motion and keyboard alternative.
- **Fog is emphasis, not access.** Unknown territory is dimmed and labelled; no
  lab, track, or role is hidden from a learner who can already see it.
- **Unmeasured stays visible as unmeasured.** A destination without enough
  evidence renders as "not yet measured", never as a zero-length bar.
- **No invented calibration.** The charts show match, confidence, and
  uncertainty as separate readings. There is no single reliability score until
  route outcomes exist to calibrate against.

## Pillars

| # | Pillar | Outcome | Depends on | Train |
|---|---|---|---|---|
| 1 | [Competency Framework](COMPETENCY-FRAMEWORK.md) | Authoritative, versioned competency model and object mappings | - | 6.0 |
| 2 | [Evidence Engine](EVIDENCE-ENGINE.md) | Evidence records, rubrics, automated collection, instructor review | Pillar 1 | 6.0 |
| 3 | [Capstone Builder](CAPSTONE-BUILDER.md) | Competency-driven capstone generation and validation (requested Priority 5 automation) | Pillars 1, 2 | 6.1 |
| 4 | [Instructor Analytics](INSTRUCTOR-ANALYTICS.md) | Cohort competency, weakest domains, failed labs, velocity, utilization, drop-off | Pillars 1, 2 | 6.1 |
| 5 | [HA and Kubernetes](HA-AND-KUBERNETES.md) | Highly available control plane and a scale-out lab node pool | Pillar 2 (evidence continuity) | 6.2 |
| 6 | [Federation](FEDERATION.md) | Signed exchange of competencies, content, rubrics, and capstones; no learner data | Pillars 1, 2, 3 | 6.3 |
| 7 | [AI Mentor](AI-MENTOR.md) | Grounded study, career, and evidence explanations with citations | Pillars 1, 2, 4 | 6.4 |
| 8 | [Career GPS charts](NAVIGATION-CONTRACT.md) | Navigation over competency evidence: position, routes, transfer, and the constellation | Pillars 1, 2 | 6.1 |

## Dependency graph

```mermaid
flowchart LR
    CF[Competency Framework] --> EE[Evidence Engine]
    EE --> DNA[Cyber DNA v3<br/>already shipped]
    EE --> CAP[Capstone Builder]
    EE --> AN[Instructor Analytics]
    CAP --> FED[Federation]
    CF --> FED
    AN --> AI[AI Mentor]
    EE --> AI
    DNA --> AI
    HA[HA and Kubernetes] --> OPS[Institutional operations]
    FED --> CONS[Multi-institution consortium]
    AI --> OUT[Explainable advising]
```

## Release train

| Release | Theme | Ships | Exit criteria |
|---|---|---|---|
| 6.0 | Foundation | Complete competency coverage, evidence model, rubrics, automated collection for flags/workbook/artifacts, instructor review workflow, analytics v1 | Every lab, quiz, assessment, capstone, and badge maps to a competency; evidence can be created, reviewed, and replayed; no learner-visible score without coverage |
| 6.1 | Capstone and cohort decisions | Capstone Builder MVP, Blue Team Analyst template, capstone evidence, the six instructor dashboards | An instructor generates, edits, validates, and publishes a capstone; every dashboard answers its question from live data with small-cohort suppression |
| 6.2 | Scale and availability | Kubernetes reference profile, HA PostgreSQL, Valkey, object storage, lab node pool, backup and disaster-recovery drills, and the `health.swocts.com` monitoring stack | Control plane survives a node loss; a lab host can drain without losing evidence; RPO and RTO met in a drill; the monitoring stack survives a monitored host loss and pages externally |
| 6.3 | Federation | Signed competency, content, rubric, and capstone bundles; import preview and diff; trust registry | Two institutions exchange a competency bundle and a capstone template; no learner row crosses the boundary |
| 6.4 | AI Mentor and academic validation | Grounded mentor, citations, evaluation harness, pilot study | Every recommendation cites evidence; no PII leaves the trust boundary; evaluation report published |
| 6.5 | Language and localization | French UI chrome, localized email/PDF, per-locale MkDocs builds, RTL groundwork | No bare-string growth; every extracted key has a French value; a French recipient receives a French email and PDF; a `dir="rtl"` smoke page does not break layout |

## Academic value

Release 6 is designed for the questions an academic review actually asks.

- **Constructive alignment.** Objectives, learning activities, and assessments
  are generated from the same competency set and validated for coverage.
- **Authentic assessment.** Capstones produce timelines, findings, remediation
  plans, and executive briefs, not only a flag.
- **Accreditation evidence.** Competency mappings support NICE/NIST work roles,
  ACM/IEEE CS2023 knowledge areas, CAE-CD outcomes, SFIA 9 skills and
  responsibility levels, and programme-level accreditation evidence. SFIA 9 is
  blocked until a commercial or academic product licence permits embedding the
  content and publishing the mapping; the personal licence is not sufficient.
  See [SFIA 9 ingestion](SFIA-9-INGESTION.md).
- **Competency-based transcripts.** Evidence produces defensible competency
  statements and Open Badges 3.0 credentials.
- **Privacy and sovereignty.** Institutions keep learner data; federation is a
  signed exchange of definitions and content.
- **Equity and inclusion.** Aggregate analytics, no learner ranking, automatic
  under-18 exclusions, and accessible evidence capture.
- **Evaluability.** Rubric reliability, coverage, time-to-readiness, and
  intervention outcomes can be measured, not asserted.

## Success measures

| Measure | Target |
|---|---|
| Labs with a reviewed competency contract | 319 of 319 (currently 230 of 319) |
| Objects with a competency mapping | 100% of labs, quizzes, assessments, capstones, badges |
| Evidence records with a rubric version and provenance | 100% |
| Capstone generation coverage of a role profile | At least 90% of critical competencies |
| Instructor dashboard load with 200 learners | Under 2 seconds at p95 |
| Small-cohort suppression | No aggregate below 5 learners |
| HA control-plane availability in a drill | 99.9% target; no evidence loss on node loss |
| Federation learner-data leakage | Zero rows; verified by a boundary test |
| AI citations to real evidence | 100% of recommendations; no uncited claim |
| Untranslated UI strings | No file grows beyond its baseline; the total does not increase between releases |

## Non-goals

- No employer, recruiter, or public learner profile. Cyber DNA affinity remains
  owner-only.
- No ranking of individual learners in analytics or capstones.
- No learner data in a federation bundle, a central warehouse, or an AI prompt.
- No LLM grading, no model-only pass/fail decision, and no replacement of
  institutional final grades.
- No claim that a competency score predicts employment.
- No rewrite of the single-host deployment; it remains the reference path.

## Risks

| Risk | Mitigation |
|---|---|
| Competency review becomes a bottleneck | Prioritize the highest-use baseline-derived contracts; publish a review queue and calibration guide |
| Evidence capture adds instructor work | Automate deterministic evidence; reserve review for rubric and artifact cases |
| Analytics become surveillance | Aggregate-only, small-cohort suppression, under-18 exclusion, no individual ranking |
| Capstone generation produces a plausible but misaligned plan | Validation gate: coverage, prerequisites, workload, evidence, assessment weights |
| Federation leaks data through metadata | Bundle schema excludes learner rows; boundary test; signed manifests |
| AI hallucinates a competency change | Tool-grounded responses, citations, confidence, deterministic fallback |
| Kubernetes makes lab networking fragile | Dedicated lab node pool with a node agent and explicit network policy; keep Compose for small sites |

## Governance

- **Competency council.** Owns taxonomy, hierarchy, scoring weights, and versioned
  changes.
- **Evidence board.** Owns rubric standards, calibration, and review appeals.
- **Federation registry.** Owns signing keys, trust lists, and bundle
  compatibility.
- **AI review board.** Owns evaluation, privacy review, and human-oversight
  policy.
- **Release gate.** No pillar ships without its acceptance criteria, tests, and
  a documented rollback.

## Documents

- [Program layer: organizations, scenarios, transcript, and analytics](PROGRAM-LAYER.md)
- [The Age of Foundations](FOUNDATIONS.md)
- [The Living Archive](LIVING-ARCHIVE.md)
- [Certification practice](PRACTICE-EXAMS.md)
- [Identity and Quests](IDENTITY-QUESTS.md)
- [Impact and Legacy](IMPACT-AND-LEGACY.md)
- [Achievements and recognition](ACHIEVEMENTS.md)
- [Competency Framework](COMPETENCY-FRAMEWORK.md) and [contract review queue](COMPETENCY-REVIEW-QUEUE.md)
- [Evidence Engine](EVIDENCE-ENGINE.md)
- [Digital Cyber Transcript](DIGITAL-CYBER-TRANSCRIPT.md)
- [Capstone Builder](CAPSTONE-BUILDER.md)
- [Instructor Analytics](INSTRUCTOR-ANALYTICS.md)
- [HA and Kubernetes](HA-AND-KUBERNETES.md)
- [Federation](FEDERATION.md)
- [AI Mentor](AI-MENTOR.md)
- [Language and localization](LANGUAGE-AND-LOCALIZATION.md)
- [API error codes](API-ERROR-CODES.md)
- [ADR 0005: Release 6 is evidence-first](decisions/0005-release-6-evidence-first.md)
