# Success requirements and recognition enhancements

Status: **content/data proposal** for student, instructor, and administrator
success. It accompanies the ready-labs content pack and expands the recognition
catalogue, badge criteria, certificate requirements, and role checklists. It
does not change the platform's scoring rules: achievements remain recognition,
never currency, and never a prerequisite or disciplinary signal.

## 1. Design rules

- Recognition is descriptive, not a score: no public learner ranking, no
  achievement-based permission, no grade.
- Every award needs evidence (verified record or manual award with evidence
  reference and note).
- Secret achievements never expose triggers or progress; under-18 learners are
  excluded from public recognition surfaces.
- Certificate wording and institutional issuer decisions remain governed by
  `docs/LEGAL-READINESS.md`; the content here specifies criteria and fields,
  not legal claims.
- Badges for track levels are generated from reviewed competency contracts;
  never hand-edit `badge-competencies.yaml`.

## 2. Student success requirements

| Stage | Requirement | Evidence / surface |
|---|---|---|
| Start | Complete first-run setup, choose a career target, open the focused catalogue | onboarding checklist, first-lab completion |
| Practice | Complete a lab with a written finding where `analyst_finding_required: true` | lab submission, evidence notebook |
| Explain | Pass the lab/track knowledge check and reflection question | quiz attempt, concept check |
| Progress | Complete every lab in a level to earn the level badge and certificate | track/level completion record |
| Prove | Submit a capstone or multi-stage lab with timeline, decision, and control | evidence review by instructor |
| Own privacy | Review consent, data contract, and sharing settings | consent record, audit log |
| Recognise | Earn values-based achievements through verified contributions or manual awards | `achievement_awards` |

Student success checkpoints: first flag, first evidence notebook, first level
badge, first track completion certificate, first capstone review. A student
who has not completed a notebook within two labs receives an in-product prompt
to write one finding, not a penalty.

## 3. Instructor success requirements

| Area | Requirement | Evidence / surface |
|---|---|---|
| Course setup | Publish course with modules, prerequisites, and access check | course workspace |
| Assignment | Only assign published labs with matching workbook and contract | assignment audit |
| Feedback | Respond to student help requests within the course SLA | coaching notes, support queue |
| Evidence review | Review notebook submissions with rubric and leave one actionable next step | review record |
| Inclusive teaching | Check accessibility, time estimates, and age-appropriate content | accessibility checklist |
| Analytics | Use aggregate, suppressed metrics; never expose peer identities | analytics export rules |
| Integrity | Report suspected assessment abuse with evidence; use the documented process | incident record |

Instructor success checkpoints: first cohort enrolled, first published module,
first evidence review completed, first feedback loop closed, first course
completion report. New instructors should complete the onboarding tour and one
evidence-review practice case before publishing a live cohort.

## 4. Administrator success requirements

| Area | Requirement | Evidence / surface |
|---|---|---|
| Operations | Healthy backend/frontend/DB, active backup timer, latest release | `/health`, `post-install-check.sh` |
| Security | Local privileged MFA enrolled; least-privilege roles; review privileged users quarterly | security settings, access review |
| Privacy | Consent notices current; retention and erasure paths tested; under-18 safeguards reviewed | privacy audit, erasure log |
| Content | New labs validated, contracts reviewed, NICE mapped, notebook classified | `validate-lab.py`, coverage audit |
| Reliability | Restore drill passed this quarter; rollback images present | backup/restore record |
| Accessibility | Manual/keyboard/screen-reader checks pass on high-traffic pages | accessibility test report |
| Recognition | Catalogue reviewed; manual awards carry evidence; badge/certificate criteria reviewed annually | recognition audit |

Administrator success checkpoints: release verified on both hosts, post-install
check with zero failures, backup/restore drill recent, quarterly access review
complete, and current content-counts documentation.

## 5. Achievements expansion (recognition layer)

Existing entries remain unchanged. Add the following **planned/manual**
recognition items to `platform/backend/app/data/achievements.yaml`. Rules named
`*_progress` are future telemetry and stay `planned` until the platform can
measure them honestly; `manual` awards need an evidence reference and note.

| Key | Title | Tradition | Category | Tier | Status / rule | Clue / earned message |
|---|---|---|---|---|---|---|
| `signal_keeper` | The Signal Keeper | Protection | Real-World Impact | secret | planned / `detection_pathway_progress` | "The loudest alert is not always the right one." / "You saw what others missed." |
| `calm_analyst` | The Calm Analyst | Protection | Real-World Impact | secret | manual / `manual` | "Confidence with evidence is a quiet skill." / "You made the hard call calmly." |
| `orbital_steward` | Orbital Steward | Discovery | Real-World Impact | secret | planned / `ntn_pathway_progress` | "Some systems can only be known through their data." / "You listened to the signal from far away." |
| `boundary_guardian` | Boundary Guardian | Judgment | Integrity | legendary | manual / `manual` | "A boundary is a promise kept in code." / "You protected the line between data classes." |
| `capture_integrity` | Capture Integrity | Judgment | Integrity | secret | planned / `cyber_physical_progress` | "Simulation is safest when it is honest." / "You proved the chain from sensor to decision." |
| `evidence_architect` | Evidence Architect | Stewardship | Builders | secret | planned / `evidence_notebook_progress` | "A finding without evidence is only an opinion." / "You made your reasoning reviewable." |
| `first_cohort_guide` | First Cohort Guide | Illumination | The Hidden Helpers | public | manual / `manual` | "Every pilot needs someone to guide the first group." / "You made the first cohort's path clearer." |
| `assessment_architect` | Assessment Architect | Stewardship | Builders | secret | manual / `manual` | "A fair rubric outlives the course it was written for." / "You designed assessment people can trust." |
| `review_mentor` | Review Mentor | Illumination | The Hidden Helpers | secret | planned / `evidence_review_progress` | "Feedback that changes a learner's next step is teaching." / "You turned review into progress." |
| `range_steward` | Range Steward | Stewardship | Builders | secret | manual / `manual` | "The platform stays healthy because someone maintains it." / "You kept the range ready for others." |
| `programme_builder` | Programme Builder | Creation | Builders | secret | manual / `manual` | "A programme is more than a list of labs." / "You built a path someone could follow." |
| `accessibility_champion` | Accessibility Champion | Service | Real-World Impact | secret | manual / `manual` | "Design for the person who arrives last." / "You opened the door wider." |
| `data_guardian` | Data Guardian | Judgment | Integrity | legendary | manual / `manual` | "Privacy is a promise kept when no one checks." / "You protected learners with care." |
| `release_sentinel` | Release Sentinel | Stewardship | Builders | secret | manual / `manual` | "Trust is rebuilt every release." / "You made change safe and reversible." |
| `community_classroom` | The Classroom Bridge | Connection | Community Legends | secret | manual / `manual` | "The distance between industry and class is one conversation." / "You connected practice to learning." |

Tier notation: valid recognition tiers are `public`, `secret`, `legendary`,
and `mythic`. Keep `status: planned` (or `manual`) until the named rule exists
and is tested; an `active` rule must exist in the recognition service.

## 6. Badges expansion

| Badge family | Requirement | Source |
|---|---|---|
| Existing level badges (50) | Every lab in the level complete; competencies from reviewed contracts | generated `badge-competencies.yaml` |
| Detection level 1–3 badges | Complete `detection-1-1`, `detection-1-2`; `detection-2-1`–`2-3`; `detection-3-1`, `detection-3-2` | contracts for new labs; generated |
| Space (NTN) level 2–4 badges | Complete `ntn-2-1`, `ntn-2-2`; `ntn-3-1`, `ntn-3-2`; `ntn-4-1`, `ntn-4-2` (plus `ntn-1-2` for level 1 completion) | contracts; generated |
| Cyber-physical CTF badge | Complete all three pack labs with evidence notebook and one control recommendation | new CTF pack contract set |
| 2027 track badges | One badge per completed level for `identity` (3–7), `vm` (1–8), `soc` (1–8), `platform` (1–9), `neteng` (1–9) | generated after labs land |
| AI agentic skill badge | Complete `ai-3-1`–`ai-3-5`; `ai-4-1`–`ai-4-3`; `ai-5-1`–`ai-5-2` with an allow/block decision each | contracts; generated |
| API security badge | Complete `web-12-1`–`web-12-10`; includes request/response evidence for each OWASP API risk | contracts; generated |
| DNS/email integrity badge | Complete `network-0-4`–`network-0-6` with resolver/receiver decision | contracts; generated |

Badge rules: no badge is awarded for a flag alone when the lab sets
`analyst_finding_required`; a badge is private by default and shown on the
learner's profile; badge criteria name the labs and competencies explicitly in
the generated file, never in free text.

## 7. Certificates expansion

Existing certificates: level completion (`OCR-<prefix>-L<level>-<digest>`) and
event certificates (`OCR-EVT-...`). Preserve those formats and privacy rules.
Proposed additions (criteria only; wording awaits institutional sign-off):

| Certificate | Eligibility | Content fields | Verification |
|---|---|---|---|
| Level completion (existing) | All labs in level complete and level badge earned | learner display name, track, level, date, level competencies, certificate ID | existing public verification; opt-in |
| Track completion (proposed) | Every level in track complete + track-level capstone/assessment reviewed | track title, levels completed, capstone title, date, issuer | new deterministic digest, public verifier opt-in |
| Evidence notebook distinction (proposed) | 80%+ of eligible labs have reviewed notebook entries with instructor sign-off | count of reviewed entries, competency domains covered, reviewer role (no reviewer identity) | verification returns validity and aggregate fields only |
| Instructor/Admin service recognition (proposed) | Manual recognition award with evidence, no grade | recipient display name, role, award title, date, verify ID | opt-in, no learner data |
| Event certificate (existing) | Competition participant opt-in and eligible award after event end | existing payload | existing |
| Cyber-physical CTF pack completion (proposed) | All three challenges solved with written control recommendation | pack title, challenges completed, date, issuer | deterministic digest, placeholders in public docs |

Rules: no certificate claim is made for a partially completed level unless the
institution approves a participation record; no real institution name is
invented; public verification returns only validity and display fields; never
scores, usernames, emails, or learner rows.

## 8. Alignment map: labs → recognition

| Lab batch | Student evidence | Badge / award link | Certificate link |
|---|---|---|---|
| Detection pathway (7) | Triage notes, detection rules, hunt timeline | Detection level badges; `signal_keeper`, `calm_analyst` | Evidence notebook distinction |
| NTN (7) | Telemetry triage, command-auth control, boundary decision | Space badges; `orbital_steward`, `boundary_guardian` | Track completion (Space) |
| IAM/VM (16) | Access review, scan evidence, risk decision, patch validation | 2027 track badges; `boundary_guardian`, `evidence_architect` | Level completion / Evidence distinction |
| SOC/Platform/NetEng (26) | Incident case, detection update, policy/hardening evidence | 2027 track badges; `signal_keeper`, `release_sentinel`, `range_steward` | Track / Evidence distinction |
| Cyber-physical CTF (3) | GPS/Modbus/CCSDS evidence + control recommendation | Cyber-physical badge; `capture_integrity` | CTF pack completion |
| AI agentic (10) | Manifest decision, permission matrix, isolation test | AI agentic badge; `boundary_guardian` | Evidence distinction |
| API security (10) | Request/response + fix for each OWASP API risk | API security badge; `evidence_architect` | Track completion (Web API) |
| DNS/email (3) | Query output, verifier output, receiver/resolver decision | DNS/email badge; `calm_analyst` | Level completion (Network 0) |

## 9. Measurement and review

- Track, per role: onboarding completion, first lab/flag time, first notebook
  submission, level badge completion, certificate issuance, manual awards.
- Instructor: course setup time, feedback response time, evidence review SLA,
  cohort completion (aggregate only, suppressed for small cohorts).
- Admin: post-install pass rate, backup/restore drill age, MFA coverage,
  content review currency, exception/access review completion.
- Review cadence: achievement catalogue annually; badge criteria when contracts
  change; certificate wording at institutional onboarding; manual award
  evidence on every award.

## 10. Implementation order when bringing this back

1. Add the new labs and regenerate contracts, outcomes, NICE mappings, badge
   competencies, and integrity/supply-chain records.
2. Apply the `achievements.yaml` additions; verify `test_recognition.py` and
   the recognition board privacy rules.
3. Add the new certification question-bank pathways and validate with
   `scripts/check-question-banks.py`.
4. Any platform changes for new certificate types, track badges, or role
   dashboards go through a separate feature change with tests and accessibility
   review.
