# OpenCyberRange competition submission package

This directory is a navigator for judges, educators, security reviewers, and
software engineers evaluating the project. It links to the authoritative
documentation instead of copying it.

**Evaluation baseline:** signed tag `v5.65.90` on commit `5ed8536a`
(25 December 2026). The signed tag, `versions.yaml`, and
[the production deployment statement](../docs/PRODUCTION-DEPLOYMENT-STATEMENT.md)
win over any summary here. Competition package files are documentation on
`main`; check out `v5.65.90` for the released software.

## Central proposition

OpenCyberRange makes practical cybersecurity education more accessible through
self-hosted, browser-based laboratories that connect guided instruction,
hands-on experimentation, and verifiable learning progress.

## Package map

| Question | Document |
|---|---|
| What is the project, and what problem does it solve? | [PROJECT-SUMMARY.md](PROJECT-SUMMARY.md) |
| What is different about it? | [INNOVATION.md](INNOVATION.md) |
| What does a learner actually gain? | [EDUCATIONAL-IMPACT.md](EDUCATIONAL-IMPACT.md) |
| Which labs demonstrate the platform? | [LEARNING-OUTCOMES-EVIDENCE-MATRIX.md](LEARNING-OUTCOMES-EVIDENCE-MATRIX.md) |
| How is it built? | [TECHNICAL-ARCHITECTURE.md](TECHNICAL-ARCHITECTURE.md) |
| How is it secured and how is data handled? | [SECURITY-AND-PRIVACY.md](SECURITY-AND-PRIVACY.md) |
| How do I install it? | [INSTALLATION.md](INSTALLATION.md) |
| How do I evaluate it quickly? | [JUDGE-QUICKSTART.md](JUDGE-QUICKSTART.md) |
| What does the 10-minute demonstration cover? | [DEMO-GUIDE.md](DEMO-GUIDE.md) |
| How were claims tested? | [TESTING-AND-VALIDATION.md](TESTING-AND-VALIDATION.md) |
| What accessibility work exists and what remains? | [ACCESSIBILITY.md](ACCESSIBILITY.md) |
| What is planned next? | [ROADMAP.md](ROADMAP.md) |
| What is not finished or not proven? | [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md) |
| Who made it, and under what licence? | [LICENSE-AND-ATTRIBUTION.md](LICENSE-AND-ATTRIBUTION.md) |
| What must be checked before submitting to a specific event? | [SUBMISSION-CHECKLIST.md](SUBMISSION-CHECKLIST.md) |

## Demonstration set (7 public labs)

| Category | Lab | Level | Time |
|---|---|---|---|
| Fundamentals / browser-first desktop | `beginning-cybersecurity-1-1-rangebox-first-steps` | beginner | 20 min |
| Network security | `network-0-2-dns-basics` | beginner | 25 min |
| Web application security | `web-3-4-postgres-injection-to-rce` | advanced | 75 min |
| Digital forensics | `forensics-3-1-live-linux-memory` | intermediate | 120 min |
| OSINT | `osint-1-4-researcher-self-audit` | beginner | 45 min |
| AI security | `ai-1-1-prompt-injection-basics` | beginner | 35 min |
| Defensive detection | `windows-11-10-host-evasion-detection` | advanced | 85 min |

All seven are public catalogue labs with workbook pages, tester manifests,
reviewed competency contracts, and static lab-release-proof passes. Their
evidence and caveats are detailed in
[LEARNING-OUTCOMES-EVIDENCE-MATRIX.md](LEARNING-OUTCOMES-EVIDENCE-MATRIX.md).

## Platform at a glance (verified 26 December 2026)

- **230 lab definitions**, **219 workbook-mapped labs**, **14 tracks**, **182
  public catalogue labs**, and **230 reviewed competency contracts** — canonical
  definitions in [docs/COUNTS.md](../docs/COUNTS.md).
- **Signed releases, CI gates, and restore evidence** — see
  [docs/PRODUCTION-DEPLOYMENT-STATEMENT.md](../docs/PRODUCTION-DEPLOYMENT-STATEMENT.md)
  and [docs/RELEASE-TEST-PLAN.md](../docs/RELEASE-TEST-PLAN.md).
- **Origin:** an independently maintained updated build of Lewis Heuermann's
  OpenCyberRange, used for the SWOCTS Cyber Range deployment. See
  [LICENSE-AND-ATTRIBUTION.md](LICENSE-AND-ATTRIBUTION.md).

## Scope of this package

These are submission and evaluation documents, not new product claims. Items
that are proposed, provisional, unverified, or blocked are marked as such in
[KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md) and in the relevant pages.
