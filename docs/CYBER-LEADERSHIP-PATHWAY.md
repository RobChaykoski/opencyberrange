# Cyber Leadership Pathway

| | |
|---|---|
| Status | **Proposal** — not scoped, not built |
| Audience | Owners, directors, managers, CIOs/CISOs, municipal, healthcare, and school-board leaders |
| Shape | 8 modules, 20-40 minutes each, plus a capstone |
| Related | [Capstone Builder](CAPSTONE-BUILDER.md), [competency taxonomy](../platform/backend/app/data/competency-taxonomy.yaml), [OpenGRC boundary](ECOSYSTEM-TOOLING-MAP.md) |

## Why this is the right next category

The catalogue is 223 labs across 13 technical tracks. That is the practitioner
market, where HTB, TryHackMe, RangeForce, and CyberDefenders already compete on
volume. The underserved buyer is the leader who must decide, fund, and defend
cyber risk — and who will never run Nmap.

The pathway is also cheap to build relative to a lab: **no container images, no
targets, no flags**. It is scenario content, a decision record, and a rubric. The
expensive part is subject-matter review, not engineering.

## Modules

| Level | Module | Learner artifact | Reuses |
|---|---|---|---|
| 1 | Cyber risk and business survival | Risk register | PROF-003, PROF-004 |
| 1 | Data discovery challenge | Data inventory | Governance docs; taxonomy gap (see below) |
| 2 | Executive decision room | Incident decision log | IR-001 to IR-011, PROF-008 |
| 2 | The cost of delay | 12-month remediation plan | PROF-003, PROF-004 |
| 3 | Boardroom governance | Board briefing | PROF-005, IR-008 |
| 3 | Cyber insurance challenge | Control evidence pack | Gap: insurance literacy |
| 4 | AI governance workshop | AI usage policy | AI-004, AI-008, AI-009 |
| 4 | Security culture simulator | 12-month culture plan | PROF-006, PROF-010 |
| — | Resilience leadership capstone | Full-year decision record | Capstone Builder, evidence engine |

Ordering within a level is deliberate: understand, decide, govern, then lead
change. Each module ends with an artifact a participant can adapt on Monday.

## Capstone

A fictional organisation, one simulated year, quarterly decisions, and a final
**leadership profile** — not a score.

The distinction matters. A "Leadership Score" invites comparison and implies
predictive validity the platform cannot support. The capstone should emit:

- the decision log with the information available at each step;
- the artifacts produced (register, plan, briefing, policy);
- a rubric result per competency, with an explicit *unmeasured* state;
- a written reflection on what they would do differently.

No leaderboard, no public profile, no employer view. That is a non-negotiable.

## Personas

Five starting profiles rather than technical tracks: small-business leader, IT
manager, director, executive, public-sector leader, healthcare leader. They
change the scenario constraints (budget, regulation, service continuity), not the
competencies measured.

## OpenGRC handoff

The strongest part of the proposal is the artifact bridge:

| Module artifact | OpenGRC object |
|---|---|
| Risk register | Risk register entries |
| Data inventory | Asset inventory |
| Incident decision log | Incident record |
| Remediation plan | Remediation actions |
| Board briefing | Executive dashboard narrative |
| Control evidence pack | Control evidence |
| AI policy | Policy document |
| Culture plan | Improvement programme |

Boundary rules:

- OpenGRC remains the system of record. The pathway produces **templates and
  examples**, never writes into a customer's GRC database.
- No learner rows cross the boundary; exports carry stable identifiers and
  aggregate counts only, matching the [evidence contract](REPORTING-ROADMAP.md).
- A learner's artifact belongs to the learner. Reuse in OpenGRC is a deliberate
  copy, not an automatic sync.

## What must be built

1. **Scenario engine (small).** A YAML scenario with phases, information
   releases, decision options, consequences, and a rubric. Rendering can start as
   a workbook page; interactivity can follow. No new images.
2. **Decision log capture.** Reuse the evidence submission object rather than a
   new table: artifact, rationale, and the information set shown.
3. **Rubric per module.** Judgement criteria, not an answer key. A "correct"
   decision does not exist; the rubric rewards reasoning under stated
   assumptions.
4. **Badge competency lists.** The coverage audit currently reports badges as
   `derived`; eight new badges would widen that gap unless each lists its
   competencies.

## Taxonomy gap (important)

The 241-competency taxonomy is technical plus professional. It has no domain for
governance and risk leadership: risk appetite, investment prioritisation, board
communication, third-party risk, insurance literacy, policy design, and
organisational change are not represented. `PROF-003 Risk Assessment` is the only
close fit and it is analyst-level.

Adding a `LEAD` domain of roughly 12 competencies is a prerequisite, with the
same contract and review discipline as the labs. That is subject-matter work, not
a content sprint.

## Guardrails

- **No ranking and no public profile.** A leadership profile is private and
  formative.
- **No LLM grading.** Rubrics are human or deterministic; AI may explain, never
  decide.
- **No real employee data.** Culture and data-discovery scenarios use fictional
  aggregates.
- **Adult learners.** Analytics and consent rules differ from the K-12 pathway;
  state them before the first cohort.
- **No compliance claims.** Completing a module does not certify anyone.

## Delivery order

1. **Executive decision room** — highest impact, reuses IR competencies, one
   scenario, one rubric.
2. **Cyber risk and business survival** — establishes the vocabulary and the risk
   register artifact.
3. **AI governance workshop** — timely, and the AI-security labs already exist to
   anchor it.

Boardroom, insurance, and culture follow once the rubric pattern is proven. The
capstone last, because it depends on the artifacts.

## Success measures

- completion of the artifact, not the module;
- rubric inter-rater agreement on a sample of decision logs;
- self-reported use of the artifact within 30 days (optional survey);
- enrolment from the target roles, not from existing technical learners.

## Open questions

1. Is this a separate catalogue area or a track inside the existing workbook?
2. Does an adult professional pathway get its own consent and retention profile?
3. Which organization reviews the scenarios for realism — a CIO, a municipal
   risk officer, an insurer?
4. Does the pathway sell as a facilitated workshop, self-paced content, or both?
