# Pilot 2 plan

**Status: Pilot 2 is the current phase.** Release 7 work is paused until the gate below is answered with evidence. The onboarding surfaces, surveys, consent statements, and inclusive-language gate shipped for this phase.

Pilot 1 proved the platform works. Pilot 2 must prove a stranger can learn
without the operator present. No new feature area should start before this gate
is answered.

## Gate

**At least 8 of 10 first-time participants with no prior OpenCyberRange
experience complete exercise one within 15 minutes without instructor
intervention.** If the gate fails, onboarding work outranks new features.

Evidence is recorded per run in `docs/human-verification.yaml` and tallied with
`python scripts/human-verification.py`. Only `fresh_eyes` runs count toward the
gate; author and staff runs show the lab works, not that it teaches. A run where
the workbook produced the correct flag and the platform refused it is recorded
as a defect, not a pass.

## Participants

10–20 people; at least half with no cybersecurity experience; at least a few who
do not know the operator. Record registration time, time to first launch, time
to first flag, completion, and where anyone abandoned.

## Six evidence areas

### 1. First-time learner validation (highest priority)

80% complete in ≤15 minutes; 70% need no assistance; 85% would return; average
survey score ≥4/5. Use the `first-lab-quick` or
`first-15-minute-feedback` template in the survey builder, with the prebuilt
onboarding consent statement.

### 2. Content QA across all labs

A lab-quality matrix over every public lab: objectives, expected outcome,
screenshot accuracy, flag validation, workbook accuracy, estimated time, and
clean-environment run. Target 100% reviewed. A single incomplete instruction can
cost more trust than ten missing features.

### 3. Environment reliability

Scenarios at 1, 5, 10, and 20 concurrent learners: 20 registrations in 30
minutes; 20 launches of the same lab; 100 flag submissions. Validate no timeout,
no data loss, and no duplicate completion records.

### 4. Instructor-free pilot

No intervention unless requested. Record where people stall, what documentation
they open, and which pages they revisit. These findings outrank feature work.

### 5. Accessibility and inclusion

The automated gate (`check-inclusive-language.py`) plus the manual checklist in
`INCLUSIVITY-SAFETY-AUDIT.md`: keyboard navigation, contrast, mobile layout,
screen reader, and the content review.

### 6. Public release readiness

Ask participants: would you use it, recommend it, let a student use it, let your
organisation use it? Target ≥80% positive.

## What must exist before Pilot 2

Operational readiness — support, communications, severity, recovery, golden
path, day-2 tracking, privacy checks, instructor kit, known issues, and the
fresh-eyes test — is specified in `PILOT-2-OPERATIONS.md`.

| Item | State |
|---|---|
| Beginner orientation (terminal, machine, commands, hostnames, flag, submission) | `BEGINNER-HELP-COVERAGE.md`, guide and launch panel |
| First-15-minutes surfaces (facts, CTA, time estimate) | sign-in and dashboard |
| Preloaded surveys with consent | survey templates and consent statements |
| **Beginner journey** (introduction → first lab → first badge → first certificate → next path) | not built |
| **"Stuck?" control** on the first lab (hint, walkthrough, support) with usage counts | not built |
| **Pilot dashboard** with the metrics below | not built |

## Pilot dashboard

Track registration completion (>95%), first lab launch (>90%), first flag
submission (>80%), 15-minute completion (>80%), return for a second lab (>70%),
survey score (>4/5), critical bugs (0), data-loss events (0). Record the results
with the release and compare against the gate.

## Decision

If the gate passes, move toward the Release 7 public pilot. If it fails, fix
onboarding before anything else — the labs are already good enough to teach.

## Baseline comparison

Pilot 2 is measured against Pilot 1, not against zero. Fill the baseline column
from the Pilot 1 record before the first Pilot 2 session, then report both
numbers side by side; a target without a baseline hides the trend.

| Metric | Pilot 1 (baseline) | Pilot 2 target |
|---|---|---|
| Registration completion | record | ≥95% |
| First lab launch | record | ≥90% |
| First lab completion | record | ≥80% |
| Completion ≤15 minutes | record | ≥80% |
| No assistance required | record | ≥70% |
| Average survey score | record | ≥4/5 |
| Would return | record | ≥85% |
| Would recommend | record | ≥80% |
| Curious to learn more | record | ≥90% |
| Critical defects | record | 0 |
| Data-loss events | record | 0 |

Use `PILOT-2-CHECKLIST.md` per session and the preloaded surveys for the
self-reported measures.
