# Awesome-list submission kit

Status: **ready-to-use community listing kit** (January 2027). This page holds
the honest positioning, eligibility notes, and ready-to-paste entries for
submitting OpenCyberRange to relevant curated GitHub lists. It does not claim
any listing already exists.

## Positioning and licence wording

OpenCyberRange is **source-available** under the PolyForm Noncommercial License
1.0.0. It is free for noncommercial use (schools, instructors, students,
researchers, personal use); commercial use, resale, and paid hosting require a
separate commercial licence. It is **not OSI-approved open source**, so never
use the phrase "open source" in a submission without qualification.

Reusable one-line description:

> OpenCyberRange is a self-hosted, source-available cyber range with 300+
> hands-on labs across web, Active Directory, network, operational technology,
> DFIR, and AI security in isolated, synthetic Docker environments.

Reusable positioning paragraph:

> OpenCyberRange is a self-hosted cyber range for classrooms and self-study. It
> ships deterministic, offline labs with hints, evidence requirements, workbook
> chapters, competency mapping, and a Docker Compose deployment. The code is
> source-available under the PolyForm Noncommercial 1.0.0 licence: free for
> noncommercial education and personal use, with a separate commercial licence
> available for paid hosting or resale. All lab targets are synthetic and run on
> isolated per-session Docker networks; no real credentials or third-party
> systems are used.

## Submission targets

| List | Fit | Priority | Action |
|---|---|---|---|
| [awesome-cyber-skills](https://github.com/joe-shenouda/awesome-cyber-skills) | **Best.** Curates free, legal hands-on environments and practical exercises. No OSI-licence requirement stated in its contribution guide. | 1 | Open a PR with the entry below and run its contents script |
| [awesome-web-security](https://github.com/qazbnm456/awesome-web-security) | Medium. Mostly web-security reading/tooling; a broad cyber range is a stretch for its categories. | 2 | Open its "Propose a resource" issue form first; only submit a YAML PR if the maintainer says it fits |
| [awesome-devsecops](https://github.com/devsecops/awesome-devsecops) | Low-medium. Has a Labs section, but last pushed May 2024 and requires "Free or Open Source" capabilities. PolyForm Noncommercial needs explicit disclosure. | 3 (optional) | Only if the maintainer accepts free noncommercial self-hosted labs; disclose commercial licence availability |
| [awesome-pcaptools](https://github.com/caesar0301/awesome-pcaptools) | None. Scope is PCAP-processing tools, not cyber ranges. | Skip | Do not submit; reference-only |
| [awesome-osint](https://github.com/jivoi/awesome-osint) | None as a primary entry. OpenCyberRange is a training range, not an OSINT tool. | Skip | Do not submit; keep reference-only |
| [awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) | Not eligible as currently licensed: requires an OSI-approved licence. | Skip | Revisit only if a separate OSI-licensed repository or dual licence is approved |

## 1. awesome-cyber-skills — ready PR

Repository: <https://github.com/joe-shenouda/awesome-cyber-skills>

### Pre-flight checklist

- [ ] Fork `joe-shenouda/awesome-cyber-skills` and branch from `main`.
- [ ] Confirm the README still has the entry absent and the chosen category's
      alphabetical order.
- [ ] Add one line in **System and Network Security** (or **Blue Team, Incident
      Response and Digital Forensics** if the maintainer prefers; ask first in a
      discussion if unsure).
- [ ] Run `python scripts/build_contents.py` so Contents badges and counts
      match.
- [ ] Verify the entry line has project name, URL, dash, one capitalised
      sentence ending in a period, on one line.
- [ ] Open a PR titled `Add OpenCyberRange`.

### Entry line

```markdown
- [OpenCyberRange](https://github.com/RobChaykoski/opencyberrange) - Self-hosted, source-available cyber range with 300+ hands-on labs across web, Active Directory, network, OT, DFIR, and AI security in isolated Docker environments.
```

Place it alphabetically between the existing `O...` entries in the chosen
category.

### PR title and body

Title:

```text
Add OpenCyberRange
```

Body:

```markdown
## What it is

OpenCyberRange is a self-hosted cyber range for classrooms and self-study. It
provides 300+ deterministic, offline labs across web/API, Active Directory,
network, operational technology, digital forensics and IR, detection, malware,
cloud/identity, platform engineering, and AI security.

## What learners practise

- Web/API exploitation, authorization, token, and WAF tuning labs
- Active Directory enumeration, Kerberoasting, ACL/delegation, AD CS, DCSync,
  trust/SIDHistory, and GPO/SYSVOL persistence
- Network, detection, forensics, OT/ICS, malware analysis, and platform labs
- Evidence-based assignments with workbook chapters, hints, and analyst findings

## Safety and deployment

- Runs locally with Docker Compose; learners launch isolated per-session lab
  networks; no real credentials or third-party targets are used
- Synthetic/offline lab data; explicit scope and safety rules in each lab
- Source-available under PolyForm Noncommercial 1.0.0: free for noncommercial
  education and personal use; commercial use or paid hosting needs a separate
  commercial licence (not OSI open source)
- Repo: https://github.com/RobChaykoski/opencyberrange

## Checklist

- [ ] Practising on it is legal, with explicit lab scope and isolation
- [ ] Actively maintained and documented
- [ ] Link points at the project itself
- [ ] Not already on the list
- [ ] Entry formatted as one sentence and placed alphabetically
- [ ] `python scripts/build_contents.py` run
```

## 2. awesome-web-security — proposal issue first

Repository: <https://github.com/qazbnm456/awesome-web-security>

Its README is generated from `data/entries/<category>.yml`; direct README edits
are rejected. It also runs a rubric bot that penalises weak category fit and
near-duplicates, so use the **Propose a resource** issue form before writing
YAML.

Suggested issue title:

```text
Propose a resource: OpenCyberRange (self-hosted hands-on labs platform)
```

Suggested issue body:

```markdown
**Resource:** OpenCyberRange - https://github.com/RobChaykoski/opencyberrange

**What it is:** A self-hosted, source-available cyber range with 300+
deterministic offline labs across web/API, Active Directory, network, OT, DFIR,
detection, malware, platform, and AI security. Each lab has a workbook chapter,
hints, automated test contract, and evidence requirements.

**Why it fits (please advise on category/type):** It includes a Web
Application Security track (OWASP Top 10 2025 and API Security Top 10 2023
labs, ZAP baseline triage, Nuclei planner, and BunkerWeb ModSecurity/CRS tuning
labs). It is a platform/community resource rather than a single article or
payload list, so I am unsure whether `type: community` under a general or
web-practices category is appropriate. Happy to submit a YAML entry using the
data model if the maintainer confirms fit.

**Licence:** Source-available under PolyForm Noncommercial 1.0.0 (free for
noncommercial use; commercial licence available). Not OSI open source.
```

Optional YAML draft if the maintainer approves (fill `id`, `category`, and
`date_added` per their schema):

```yaml
- id: opencyberrange
  url: https://github.com/RobChaykoski/opencyberrange
  title: OpenCyberRange
  author:
    name: Rob Chaykoski
    url: https://github.com/RobChaykoski
  category: practices-application
  type: community
  languages: [en]
  difficulty: intermediate
  date_added: 2027-01-01
  status: active
```

Do not edit the generated READMEs by hand; run their generator and schema
verification scripts if a PR is invited.

## 3. awesome-devsecops — optional, low priority

Repository: <https://github.com/devsecops/awesome-devsecops>

If the maintainer accepts a free noncommercial self-hosted training environment,
propose adding under **Training > Labs** using the list's existing style:

```markdown
- [OpenCyberRange](https://github.com/RobChaykoski/opencyberrange) - Self-hosted, source-available cyber range with DevSecOps, platform, web/API, and detection labs in isolated Docker environments; free for noncommercial use, commercial licence available. (P)
```

Only mark the `(P)` commercial note if that matches the maintainer's convention
for entries with paid/commercial options. Do not describe the project as open
source. Given the list's last update in May 2024, treat this as optional.

## Repository preparation before submitting

- [ ] README top section states one-line positioning, self-hosted, 300+ labs,
      synthetic/isolated environments, licence, and licence distinction.
- [ ] GitHub repository description and topics set
      (`cybersecurity`, `cyber-range`, `security-training`, `hands-on-labs`,
      `ctf`, `devsecops`, `education`, `docker`).
- [ ] Public docs/quickstart link works and shows screenshots or a sample lab.
- [ ] `LICENSE`, `LICENSING.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
      `SECURITY.md`, and release tags are present.
- [ ] Links in the submission resolve over HTTPS without redirects.

Suggested repository metadata:

```text
Description: Self-hosted, source-available cyber range with hands-on security labs, isolated Docker targets, and instructor-ready workbook content.
Topics: cybersecurity, cyber-range, security-training, hands-on-labs, ctf, devsecops, education, docker
```

## Tracking

Record each submission date, URL, outcome, and maintainer feedback in the
weekly release notes or a tracking issue. Re-submit only if the maintainer asks
for changes; do not spam unrelated lists. Once listed, keep the project actively
maintained and re-check dead links before asking for updates.
