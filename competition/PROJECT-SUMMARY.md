# Project summary

## Problem

Practical cybersecurity education usually depends on complex lab
infrastructure, installed desktop tooling, careful isolation, and time-consuming
instructor setup. That excludes schools and community programs with limited
technical staff, and it makes progress hard to evidence beyond "the flag was
captured".

## Solution

OpenCyberRange is a self-hosted teaching platform that combines:

- browser-accessible lab desktops (**RangeBox**),
- isolated Docker lab environments with per-learner networking,
- integrated workbooks and guided exercises,
- structured tracks from beginner fundamentals to advanced exploitation and
  defensive operations,
- automated flag validation and progress tracking,
- instructor course management, cohort reporting, and verified certificates,
- evidence, competency contracts, privacy controls, and export/erasure support.

One Ubuntu server runs the Community / Academic single-host profile. Institutions
can run it on their own infrastructure instead of sending learner activity to a
third-party service.

## Who it is for

- **Learners and self-learners** who need a browser-first path into hands-on
  security work.
- **Instructors** who need to assign labs, monitor progress, and assess outcomes
  without operating the infrastructure themselves.
- **Institutions** that need local control, privacy-aware defaults, SSO options,
  and reproducible releases.

## What exists at the evaluation baseline

Verified in the repository at `v5.65.90` (25 December 2026):

| Item | Value | Source |
|---|---|---|
| Lab definitions | 230 | [docs/COUNTS.md](../docs/COUNTS.md) |
| Workbook-mapped labs | 219 | [docs/COUNTS.md](../docs/COUNTS.md) |
| Tracks | 14 | [docs/COUNTS.md](../docs/COUNTS.md) |
| Public catalogue labs | 182 | [docs/COUNTS.md](../docs/COUNTS.md) |
| Reviewed competency contracts | 230 | `platform/backend/app/data/competency-contracts.yaml` |
| Architecture and trust boundaries | documented | [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) |
| Security validation plan | documented | [docs/security/SECURITY-VALIDATION-PLAN.md](../docs/security/SECURITY-VALIDATION-PLAN.md) |
| Release test plan | 20 tests defined | [docs/RELEASE-TEST-PLAN.md](../docs/RELEASE-TEST-PLAN.md) |

## Provenance

OpenCyberRange is based on the original OpenCyberRange / OCR-Lite project by
**Lewis Heuermann** ([syntaxoverride/opencyberrange](https://github.com/syntaxoverride/opencyberrange)).
This repository is an independent updated build maintained by Robert
Chaykoski, used for the SWOCTS Cyber Range deployment. It is not an official
upstream release and is not endorsed by the original author. The original
copyright and PolyForm Noncommercial License 1.0.0 remain in force. Full
details: [LICENSE-AND-ATTRIBUTION.md](LICENSE-AND-ATTRIBUTION.md).

## Honest evaluation boundary

The repository contains strong automated evidence for build, security, and
content checks, plus recorded deployment and restore drills. It does **not**
contain a completed external accessibility audit, a third-party penetration
test, or a controlled study proving learning gains. Those limits are listed in
[KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md).
