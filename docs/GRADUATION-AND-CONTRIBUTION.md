# Graduate journey: from learner to community builder

OpenCyberRange has **no true 100% complete state**. The curriculum ends; the
learner's journey continues as practitioner, specialist, builder, mentor,
researcher, or community leader.

```
LEARNER
  │
  ▼
OPEN CYBER RANGE GRADUATE
  │  certificate · transcript · portfolio · Career GPS report · graduate badge
  ▼
CHOOSE YOUR NEXT PATH
  ├── Practitioner   ├── Specialist   ├── Builder   ├── Mentor   └── Researcher
  ▼
COMMUNITY CONTRIBUTION
  │  improve · create · support · share
  ▼
LEGACY ARCHIVE
```

## Stage 1 — Graduate

**Requirements:** every required pathway complete; competencies demonstrated by
accepted evidence across domains; capstone reflection completed.

**Rewards:** graduate certificate, skills transcript, portfolio export, graduate
badge, graduate archive entry.

**Reflection (three questions, stored with the graduation record):**

- What did you enjoy most? (web security, malware, networking, forensics, threat
  hunting, AI security, GRC, cloud, other)
- What challenged you most?
- Where do you want to grow next?

The reflection is the first Career GPS data point and part of the learner's
evidence, not telemetry.

## Stage 2 — Career GPS assessment

Derived only from verified work: completed labs, topics explored, reflections,
challenge preferences, and contribution history. Output is a short list of
demonstrated strengths with evidence, for example:

| Strength | Evidence |
|---|---|
| Investigator | OSINT, forensics, incident response, threat hunting |
| Builder | secure coding, web security, scripting, automation |
| Defender | SOC, log analysis, monitoring, detection |

No strength is claimed without evidence; "not measured" is not "weak".

## The five paths

| Path | Mission | Unlocks | Outcome |
|---|---|---|---|
| **Practitioner** | Apply skills in realistic scenarios | multi-day incidents, case studies, purple-team exercises, operational simulations | workplace readiness |
| **Specialist** | Develop depth in one area | SOC/SIEM/detection, DFIR, offensive, GRC, AI security tracks | specialization transcript |
| **Builder** | Create content for others | lab author tools, workbook templates, challenge designer, scenario builder | contributor status |
| **Mentor** | Help others succeed | welcome, answer, review submissions, community participation | mentorship portfolio (guide → coach → mentor → champion) |
| **Researcher** | Advance knowledge | educational studies, surveys, learning analytics, new teaching approaches | research contributor status |

Each path has its own progression, its own evidence, and its own review gate. A
learner may change paths; the archive keeps the history.

## Stage 3 — Community contribution

Four categories, all credited in the archive and none ranked publicly:

- **Improve** — fix workbooks, content, accessibility.
- **Create** — new labs, challenges, pathways.
- **Support** — mentor learners, review exercises, facilitate workshops.
- **Share** — present case studies, run demonstrations, publish lessons.

Contribution is earned, not bought by completion: reporting an issue is open to
any learner; suggesting a hint needs the exercise completed and one instructor
review; mentoring needs a completed pathway and nomination; authoring needs the
builder path, review, and a signed competency contract.

## Stage 4 — Legacy archive

The archive grows over time and is learner-owned and exportable:

```
2027  completed first exercise
2027  earned first badge
2028  completed OpenCyberRange
2028  mentored first learner
2029  authored first lab
2030  community contributor
```

The archive is the answer to "what did this add up to?", not a completion count.
Contribution credit survives account deletion only as de-identified aggregate.

## Archive voice (2040)

The operational paths above are how the platform talks to a learner **today**.
The archive is how the same person is described **later**. Keeping the two
vocabularies separate matters: a learner looking for a SOC job should not have
to decode poetry, and an archive should not sound like a job board.

In 2040 the graduates of 2026–2030 are remembered collectively as **the
Preservation Generation** — the people who learned during the expansion years
and established the foundations of modern cyber-learning communities.

| Archive path | What they did | Present-day equivalent | Archive title | Recorded legacy |
|---|---|---|---|---|
| **Steward** | preserved and strengthened systems already entrusted to them | SOC analyst, security engineer, administrator, blue team | Keeper of Continuity | systems protected, learners assisted, incidents resolved |
| **Cartographer** | mapped unknown terrain and revealed routes others could follow | threat hunter, DFIR, OSINT, research analyst | Mapper of Hidden Paths | investigations, patterns discovered, threats documented |
| **Architect** | built structures future generations relied upon | secure developer, security architect, platform or cloud engineer | Builder of Foundations | labs and tools built, systems designed, defences improved |
| **Chronicler** | ensured knowledge survived beyond its creators | educator, author, technical writer, community leader | Voice of the Archive | guides, classes, workbooks, preserved knowledge |
| **Pathfinder** | crossed frontiers before clear maps existed | AI security, emerging technology, advanced research | First Across the Horizon | techniques explored, capabilities tested, pathways established |
| **Guardian** | protected people and institutions in uncertain periods | incident response, governance, risk, security leadership | Bearer of Trust | communities protected, risks reduced, trust maintained |

The archive records five kinds of legacy rather than a completion count:

- **Discoveries** — what was learned.
- **Foundations** — what was built.
- **Preservation** — what was protected.
- **Guidance** — who was helped.
- **Horizons** — what was explored.

Status evolves in both registers: **Seeker → Graduate → Steward /
Cartographer / Architect / Chronicler / Pathfinder / Guardian → Legacy Holder**.

### Rules for using the archive voice

1. The present-day UI uses operational names. The archive narrative may use the
   2040 names.
2. A learner chooses their legacy path; it is never inferred from a job title.
3. The archive cites evidence for every line it prints ("investigations: 12",
   not "great investigator").
4. No hierarchy: Guardian is not senior to Chronicler; they are different
   legacies.
5. The archive is exportable, and the learner may correct or retire their own
   entry.

## Your interpretation, their record

The journey, the archive voice, and the 2040 framing are the **learner's
interpretation**. They belong to the learner: editable, exportable, and never
shown as a credential.

An employer receives a separate **skills transcript** — competencies, evidence
counts, assessment methods, dates, and who verifies them — with no narrative,
reflections, badges, or ranking. See [`SKILLS-TRANSCRIPT.md`](SKILLS-TRANSCRIPT.md)
and the schema in `skills-transcript.schema.json`. Both artefacts come from the
same accepted evidence; the transcript may not claim what the evidence cannot
prove, and the narrative may not imply verification it does not have.

## What "finished" means

Not "223 of 223 labs". Completion is **pathway-scoped**: every exercise in the
learner's pathway, its required competencies demonstrated by accepted evidence,
and its assessment lab passed. A Linux pathway graduate has finished something
real even though web, malware, and OT remain.

## Mapping to what exists

| Capability | Base | Gap |
|---|---|---|
| Certificate, badge, portfolio | certificates, achievements, evidence | one graduation event that ties them together |
| Narrative | evidence, reflection (planned) | template citing verified work |
| Career GPS | Cyber DNA, Career GPS | completion-triggered report |
| Advanced missions | campaigns, capstones | mission format beyond single labs |
| Contribution | issue reporting (planned), reviews | workflow, credit, and archive entry |
| Builder | Exercise Studio, capstone builder | apprentice → builder progression |
| Legacy archive | archive, portfolio | exportable timeline |

## Release boundary

- **Pilot 2:** copy only. No completion message may tell a learner they are
  finished with cybersecurity.
- **Release 7:** graduation page (Stage 1), Career GPS report, archive timeline,
  path selection.
- **Later:** advanced missions, builder and mentor workflows, contribution
  credit, research path.

## Constraints

- No global completion percentage across all labs.
- No public leaderboard or ranking of contributions.
- No strength claim without evidence.
- The archive is learner-owned and exportable.
- Graduation is a transition, never a dead end.
