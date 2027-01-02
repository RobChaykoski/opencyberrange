# OSINT resources

Status: **reference register for the OSINT and forensics tracks.** These tools
are not vendored, and none is required to complete a lab.

The platform teaches with deterministic, offline evidence. External tools are
listed so instructors can extend a lab or a capstone without turning a hosted
exercise into a live-internet investigation.

| Tool | Licence | What it adds | Platform handling |
|---|---|---|---|
| [ArchiveBox](https://archivebox.io/) | MIT | Capture a dated, hashed snapshot of a public page as evidence | Optional external service; safe to bundle with the MIT notice |
| [OSINT Case](https://osintcase.com/) | GPL-3.0 | Organise subjects, links, timelines, and an evidence vault into a report | Reference only; learner installs it locally |
| [Gephi](https://gephi.org/) | GPL-3.0 | Turn an entity graph into centrality and shortest-path findings | Reference only; learner installs it locally |
| [Cytoscape](https://cytoscape.org/) | LGPL-2.1 (desktop); MIT (Cytoscape.js) | General graph platform for lab, network, metadata, and traffic maps | Reference only; Cytoscape.js for an in-app graph |
| [OSINTNATOR](https://osint.churchofmalware.org/) | Proprietary, free hosted service (Church of Malware); no redistribution | Run one lookup per identifier across selectable public sources and keep each result's provenance | Reference only; instructor demonstration on their own or a consenting adult's footprint. Never a learner target or an assessment path |

The licence, attribution, and redistribution record lives in
`platform/backend/app/data/external-datasets.yaml`; the handling rules are in
[External open datasets](SECURITY-DATASETS.md).

## External indexes

Reference directories an instructor can browse while preparing a lab. Nothing
from them is vendored, and none is assigned to a learner.

| Index | Licence | Use | Caveat |
|---|---|---|---|
| [OSINT Framework](https://osintframework.com/) | MIT (code and data, Justin Nordine) | Category tree for username, email, domain, image, and geolocation tooling; its `T`/`D`/`R`/`M` legend (local install, Google dork, registration, manual URL edit) teaches tool selection | Hundreds of external targets, each with its own terms and paywall; verify before use |
| [awesome-osint](https://github.com/jivoi/awesome-osint) | CC-BY-SA-4.0 | Broad curated index of OSINT tools, sources, and research techniques | Link only; derived lists keep the CC BY-SA 4.0 notice; verify each target's own terms and never substitute real people or organisations for lab targets |

Rules for using an index:

- **Link, do not mirror.** These change continuously; a copy is stale immediately.
- **Verify the target, not just the index.** MIT covers the framework, not the
  tools it points at.
- **Keep the lab synthetic.** Never substitute a real person, domain, or
  organisation for a lab target, even for a demonstration.
- **Prefer evidence-producing tools.** A dated screenshot, hash, or archive is
  worth more than a live query that cannot be reproduced.

## ArchiveBox

A self-hosted web archiver. It saves a page, its media, and a timestamp so a
finding can be reproduced after the page changes.

- **Good fit:** `osint-1-1-public-footprint` (snapshot your own public
  footprint), `osint-1-4-researcher-self-audit` (attach a dated capture to the
  finding), `osint-2-2-public-homepage` (capture the synthetic target page), and
  web-evidence work in the Digital Forensics track.
- **Classroom rule:** capture only the synthetic or permissioned pages the lab
  provides. Do not point it at a real person, employer, or third-party site.
- **Licensing:** MIT. An institution may run it beside the platform, or bake an
  unmodified copy into an image, provided the MIT notice travels with it.

## OSINT Case

A local investigation workspace: subjects with identifier types, confirmed,
probable, and doubtful links, a timeline, an evidence vault with an audit log,
and PDF or single-file HTML reports.

- **Good fit:** `osint-1-4-researcher-self-audit` (findings, owner, due date,
  verification), `osint-2-1-source-code-intelligence` and
  `osint-2-4-public-profile` (entity and link mapping), and a capstone that
  needs a defensible case file.
- **Classroom rule:** use the fictional sample cases or the learner's own
  synthetic evidence. The tool is local and sends no telemetry.
- **Licensing:** GPL-3.0. Reference-only by default: the learner installs it
  with `pipx` or the distribution package. If an institution bakes it into a
  shared lab image, it must keep the tool unmodified, include
  `THIRD_PARTY_LICENSES/GPL-3.0.txt`, and offer the corresponding source. The
  platform is a separate program, not a derivative work.

## Gephi

A desktop graph-analysis application for link analysis.

- **Good fit:** `osint-1-1-public-footprint` (map the identifiers a stranger can
  correlate), `osint-2-4-public-profile` (confirmed versus probable links), and
  any exercise that asks for centrality or a shortest path across synthetic
  entities. It also suits network and directory graph discussions where the
  data is synthetic.
- **Classroom rule:** export a small synthetic edge list; do not import learner
  records or real personal data.
- **Licensing:** GPL-3.0, with the same source-offer rule as OSINT Case.

## Cytoscape

A general network-analysis and visualization platform. The desktop application
is LGPL-2.1; Cytoscape.js is the MIT-licensed browser library.

- **Good fit:** the same link-analysis labs as Gephi, plus lab and network
  topology diagrams and the OpenGRC metadata and AI-call graphs described in the
  [Ecosystem tooling map](ECOSYSTEM-TOOLING-MAP.md).
- **Classroom rule:** synthetic edge lists only. Do not import learner records,
  prompts, or payloads.
- **Licensing:** LGPL-2.1 for the desktop app, which permits use and linking with
  a notice and source access; Cytoscape.js is MIT and is the preferred option for
  an in-app graph.

## OSINTNATOR

A free, account-less, public-source research tool from the Church of Malware.
Each filled identifier — name, username, email, phone, street address with
city/state/ZIP, or website — becomes its own lookup across the sources the
researcher selects, and every result carries its source. Results live in the
session for 30 minutes; the service allows five searches per 10 minutes per
visitor IP.

- **Good fit:** `osint-1-1-public-footprint` (show how far one identifier
  spreads), `osint-1-4-researcher-self-audit` (run it against your **own**
  footprint, then decide what to remove), and the confirmed-versus-probable
  discussion in `osint-2-4-public-profile`.
- **Classroom rule:** it is a hosted service, so every input leaves the
  institution. Never enter a learner's details, a real subject, or a lab
  target. A demonstration uses the instructor's own footprint or a consenting
  adult's, and the class discusses the output rather than collecting on a
  third party. Our labs stay synthetic.
- **Why it is not an assessment path:** live queries are rate-limited and
  non-reproducible. If a result matters, capture it with ArchiveBox and attach
  the hash and timestamp.
- **Framing worth keeping:** the tool states that a public mention is evidence
  to review and does not establish identity or ownership — the same rule our
  evidence model applies to a correlation.
- **Licensing:** proprietary hosted service, free to use, no licence to
  redistribute or mirror. Link it; do not vendor it.

## Decision on new labs

No new lab is added in this change. The four tools are strong extensions, but a
hosted lab must stay deterministic and offline, and the GPL tools carry a source
offer if they are baked into an image. The registry and this page let an
instructor extend an existing lab now.

If a lab is added later, the best candidates are:

1. **OSINT-1-5 — Evidence capture.** Capture a synthetic page with ArchiveBox,
   record the hash and timestamp, and attach both to a finding.
2. **OSINT-2-6 — Link analysis.** Given a synthetic entity table, build the
   graph in Gephi and defend a centrality or shortest-path conclusion.
3. **A capstone case file.** Use OSINT Case to organise the evidence a learner
   already collected, then export the report.
