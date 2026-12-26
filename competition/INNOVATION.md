# Innovation and differentiation

The innovation is the **integration** of browser-based practice, guided
instruction, and assessment evidence in one self-hosted platform. Docker,
WireGuard, Vue, FastAPI, and PostgreSQL are implementation choices, not claims
of novelty by themselves.

## What the combination makes possible

| Capability | Educational value |
|---|---|
| Browser-based RangeBox desktop | Lowers the setup barrier so a learner can begin in a browser rather than installing a VPN client and desktop tools first |
| Per-session isolated lab environments | Lets learners experiment safely while keeping sessions and data separate |
| Integrated workbooks beside the lab | Connects instructions, commands, expected observations, and analysis in one workspace |
| Progressive tracks and levels | Organises skills from first steps through advanced topics instead of presenting an undifferentiated list of challenges |
| Automated flag validation and evidence | Gives immediate feedback, while reviewed competency contracts describe what evidence counts beyond the flag |
| Instructor course management and reporting | Supports classroom delivery, cohorts, assignments, and progress visibility |
| Privacy-aware learner records | Consent, export, erasure, and suppression-ledger controls are part of the data model |
| Self-hosted deployment | Gives an institution control over its infrastructure and learner data |
| Breadth across disciplines | Covers fundamentals, network, web, forensics, OSINT, AI security, identity, OT, malware, and defensive detection |

## What is specifically unusual

1. **RangeBox as the beginner path.** The first Beginning Cybersecurity lab is
   designed around a browser-accessible desktop and a terminal, with WireGuard
   reserved for labs that require it.
2. **Completion is not the only assessment unit.** Competency contracts,
   evidence types, analyst answers, artifacts, and human-verification ledgers
   exist alongside flags. The project is explicit that a flag demonstrates task
   completion, not necessarily broad competency.
3. **Operational release evidence is part of the repository.** Signed tags,
   a signed supply-chain lock, CI security gates, deployment statements, and
   restore-drill records travel with the content.

## What is not claimed

- Not claimed as the first or only platform to use containers, VPNs, or browser
  desktops for cyber training.
- Not claimed as proven to improve learning outcomes through a controlled study.
- Not claimed as independently penetration-tested or accessibility-certified.

Related: [EDUCATIONAL-IMPACT.md](EDUCATIONAL-IMPACT.md),
[TECHNICAL-ARCHITECTURE.md](TECHNICAL-ARCHITECTURE.md),
[KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md).
