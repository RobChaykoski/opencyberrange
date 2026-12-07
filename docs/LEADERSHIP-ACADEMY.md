# Cyber Leadership Academy — pilot design record

Status: **proposed. No platform code, no cohort, and no certification.**
This page records the design and the evaluation framework so the decision can be
reviewed before anything is built.

The question the pilot answers:

> Can we help current and future leaders make better cybersecurity decisions
> using evidence, governance, risk, and realistic scenarios rather than
> technical tools alone?

## 1. Scope

A six-month **capability-development** pilot for 20-30 participants, deliberately
mixed across technical leads, IT managers, security practitioners,
compliance/audit, business leaders, and emerging leaders. It is not a
certification, not a bootcamp, and not a replacement for technical tracks.

| Month | Theme | Deliverable |
|---|---|---|
| 1 | Understanding the business | One-page organisational risk summary |
| 2 | Governance and compliance | Control-improvement roadmap |
| 3 | Incident leadership | Incident decision log |
| 4 | Cybersecurity economics | 12-month investment roadmap |
| 5 | AI governance and AI risk | AI governance package |
| 6 | Executive cyber crisis (capstone) | Executive briefing, recovery plan, lessons learned |

Monthly rhythm: one 90-minute live session, individual work, a small-group
case review, and a submitted deliverable.

## 2. Guardrails

These are not preferences. They follow the Release 6 constraints and the
platform's existing privacy model.

- **No ranking, no employer view, no public learner profile.** The capability
  view is self- and instructor-scoped.
- **No LLM grading.** Rubrics are explicit; the instructor remains the final
  authority.
- **One scoring pipeline.** Leadership evidence uses the same
  evidence → competency → transcript path as labs. A second score that
  disagrees with the transcript is a defect.
- **OpenGRC stays the system of record** for controls, frameworks, risk, and
  audits. OCR emits stable, aggregate evidence; it does not copy GRC tables.
- **No raw employer data by default.** Risk registers, incident logs, and
  policies can contain real organisational detail. The platform stores the
  fictional scenario artifact, a sanitised excerpt, or an attestation hash and
  keeps the real document in the organisation's own system.
- **Consent and retention apply.** Organizational artifacts are the most
  sensitive material the platform would ever hold; they need their own
  purpose, retention, and deletion path.

## 3. What the platform already provides

| Pilot element | Existing asset |
|---|---|
| Mission-driven framing, not lab lists | `platform/backend/app/data/journeys.yaml` (includes *Protect healthcare*, *Defend communities*) |
| Scenario deliverables and rubrics | `platform/backend/app/data/rubrics/` — `analyst-answer`, `capstone-brief`, `vulnerability-report`, `blue-team-timeline`, `automatic-check` |
| Evidence over completion | `lab_submissions` (notebook, timeline, findings, attack mapping) + `report_questions` on every lab |
| Capability evidence | competency contracts, competency taxonomy, Cyber DNA evidence |
| Plain-language risk | the OpenGRC ownership split: OCR produces evidence, OpenGRC owns controls and risk |
| Pilot measurement | `scripts/pilot-metrics.py`, `scripts/lab_friction_report.py`, graded submissions |
| Pre/post knowledge | `certification-question-banks.yaml`, survey templates |

The leadership layer is therefore a **projection of existing evidence**, not a
new scoring engine. That is the differentiator: a technical event and a
leadership decision can produce evidence on the same competency axes.

The control-side interface is defined in
[OPENGRC-TRAINING-CONTROL-CONTRACT.md](OPENGRC-TRAINING-CONTROL-CONTRACT.md):
OCR exports a versioned training-to-control map and aggregate evidence; OpenGRC
keeps the control catalogue and decides what each control requires.

## 4. The gaps that must be built

1. **Governance, risk, and leadership competencies.** The taxonomy has domains
   for `IR`, `AI`, and `PROF`, but nothing that expresses governance, risk
   appetite, investment trade-offs, or executive communication. Proposed
   additions (IDs are placeholders until the taxonomy is reviewed):
   `GOV-001` control and evidence literacy, `GOV-002` compliance obligation
   mapping, `RISK-001` risk identification, `RISK-002` prioritisation and
   trade-offs, `LEAD-001` incident decision-making, `LEAD-002` executive
   communication, `ECON-001` security investment reasoning.
2. **A scenario object that is not a lab.** Labs require a flag. A tabletop
   produces a decision record. Either `journeys` grows a scenario kind, or a
   thin `scenario_submissions` object reuses the submission and rubric
   machinery.
3. **A capability projection.** A read-only, domain-level view derived from
   competency evidence, with the same suppression and "unmeasured, not zero"
   rules as the transcript.
4. **Document-first scenario authoring.** Current content assumes a terminal.
   Leadership scenarios assume briefs, budgets, evidence packs, and briefings.

## 5. Evaluation framework

Five levels, with the instrument and the owner for each. Only L1-L3 can be
measured inside the platform; L4-L5 need an external instrument.

| Level | Question | Instrument | Where it lives |
|---|---|---|---|
| L1 | Did participants value it? | Post-session survey, NPS | survey templates |
| L2 | Did they learn concepts? | Pre/post knowledge check | question bank |
| L3 | Did behaviour change? | Rubric-scored artifacts, 2 raters on a sample | submissions + rubrics |
| L4 | Did organisations benefit? | 90-day follow-up: artifacts created, changes made, plans approved | external survey, recorded as attestation |
| L5 | Is the model worth scaling? | Pilot report and decision | this document |

### Success criteria and how they are measured

| Criterion | Target | Source |
|---|---|---|
| Program completion | 80% | attendance + deliverable record |
| All major deliverables submitted | 75% | submissions |
| Leadership capability improvement | 70% | rubric-scored artifacts, pre/post |
| Usable roadmaps created | 60% | artifact rubric |
| New governance artifacts | 50% | artifact rubric + attestation |
| At least one recommendation implemented | 40% | 90-day follow-up |
| Net Promoter Score | > 40 | survey |
| Satisfaction | > 4.0 / 5 | survey |
| Recommendation rate | > 80% | survey |

### Capability domains

| Domain | Measures | Evidence |
|---|---|---|
| Governance | controls, evidence, compliance obligations | control matrix, gap analysis |
| Risk management | identification, assessment, prioritisation | risk register, investment case |
| Incident leadership | decision quality, escalation, communication, recovery | decision log, tabletop |
| Business communication | clarity, executive appropriateness, actionability, evidence support | briefing artifact |
| AI governance | inventory, risk analysis, recommendations, control mapping | AI governance package |

Scale per domain: **Emerging / Developing / Proficient / Advanced**, defined by
rubric anchors, not by a percentage.

### Monthly evidence

| Month | Assessment | Artifact |
|---|---|---|
| 1 | Risk register quality, asset completeness, prioritisation rationale | risk register (1-5 rubric: inconsistent → linked to business outcomes) |
| 2 | Control mapping, gap identification, evidence requirements | control matrix, gap analysis, improvement plan |
| 3 | Decision quality and communication quality | incident decision log |
| 4 | Resource allocation, budget prioritisation, trade-off justification | investment roadmap |
| 5 | Policy completeness and governance quality | AI inventory, risk assessment, policy |
| 6 | Capstone, 100 points across situation understanding (20), decision quality (25), communications (20), governance (15), recovery planning (20) | executive briefing, recovery plan, lessons learned |

### Organisation impact (Month 6, repeated at 90 days)

- **Created:** risk register, roadmap, AI policy, incident plan, governance view.
- **Changed:** new control, process, committee, or reporting line.
- **Planned:** budget proposal, staffing request, approved investment.

### Evidence portfolio

Per participant: risk register, governance roadmap, incident decision log,
security investment plan, AI governance package, executive crisis report. This
is the deliverable, not a badge.

## 6. Evaluation risks

These are the places the framework can produce a confident answer that is wrong.

1. **Rater reliability.** "70% improved" is only meaningful if the rubrics are
   applied consistently. Double-mark a 20% sample and report agreement; without
   it, an improvement can be rater drift.
2. **Attribution at L4.** A 40% implementation rate is influenced by budget,
   politics, and timing. Report it as observed, not as proof the pilot caused it.
3. **Self-report bias.** Pre/post confidence scores measure confidence. Use them
   as a secondary signal; the artifact rubric is the primary evidence.
4. **"No grades" versus a 100-point capstone.** Keep the rubric for feedback and
   evidence. Do not rank participants, publish scores, or convert them to a
   league table.
5. **Small n.** NPS > 40 across 20-30 participants has wide uncertainty. Report
   the interval; do not gate a scale decision on a single threshold.
6. **Employer-data leakage.** The most valuable artifacts are the most
   sensitive. Default to fictional or sanitised content; never upload a real
   risk register without a purpose, retention, and deletion decision.
7. **Facilitator load.** Six months of rubric marking is instructor time, not a
   platform feature. Budget it before recruiting a cohort.

## 7. Smallest pilot slice

Do not start with six months. Prove one scenario end to end: **Month 3,
healthcare ransomware tabletop**.

It exercises the whole chain — evidence review, decision quality,
communication, rubric, capability projection — and it is the most reusable
content if the pilot succeeds.

Four pieces:

1. a `report`-based scenario with no flag;
2. a decision-log rubric;
3. three or four governance/risk/leadership competencies;
4. a read-only capability projection for participant and instructor.

Acceptance criteria for the slice:

- a participant submits a decision log without a terminal;
- two raters score the same log and agree within one band;
- the submission produces competency evidence that appears on the learner's
  own view and nowhere public;
- the artifact is stored or attested according to the consent and retention
  rule chosen in section 2;
- no new scoring engine and no change to the transcript's meaning.

If the slice works, Months 1, 2, 4, and 5 are content variations. If it does
not, more curriculum will not fix it.

## 8. Open decisions

1. Which competency IDs are added, and do they belong to `PROF` or a new
   `GOV`/`RISK` domain?
2. Is a leadership scenario a `journey`, a new `scenario` object, or a lab with
   the flag requirement removed?
3. What exactly crosses the OpenGRC boundary — control references and aggregate
   evidence, or artifact hashes only?
4. Who marks, how many hours per participant, and what is the moderation rule?
5. What is the retention period for organisational artifacts, and who can
   delete them?
6. Is the pilot a paid offering, a research study, or both? Consent language
   depends on the answer.

## 9. Next step

Write the Month 3 scenario as a draft, define its rubric and the proposed
competency IDs, and prototype the capability projection behind a feature flag.
No public surface, no enrollment, no claims until the slice is evaluated.
