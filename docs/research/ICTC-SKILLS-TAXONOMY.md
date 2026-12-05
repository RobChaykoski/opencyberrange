# ICTC skills taxonomy: extraction and crosswalk

| | |
|---|---|
| Source | <https://etalentcanada.ca/skills-mapping-tool/selection> |
| Publisher | Information and Communications Technology Council (ICTC), eTalent Canada |
| Retrieved | 5 December 2026 |
| Method | Parse the rendered selection page; skill labels and Drupal taxonomy term ids |
| Data | [`skills.json`](ictc-skills-taxonomy/skills.json), [`skills.csv`](ictc-skills-taxonomy/skills.csv) |
| Totals | **11 categories, 451 skills** |
| Use | Learner-facing career matching and transcript vocabulary |

## What the tool actually is

- A Drupal 10 page (`ictc_etalent` theme). Skills are taxonomy terms rendered as
  `span.skill-item` with `data-skill-id`, `data-skill-label`, and
  `data-category`; each has a matching hidden checkbox `skills[<id>]`.
- The learner picks **three or more** skills. A small JS behaviour
  (`ictcSkillsMatchingTool`) filters by label, toggles `.active`, re-enables the
  submit button once three are selected, and updates a warning line.
- The form **posts back to the same path** (`/skills-mapping-tool/selection`).
  There is no JSON:API on the site (`/jsonapi` is 404), so nothing is exposed as
  a feed; the data below comes from the rendered HTML.
- The career/program matching step is server-side and was **not reproduced**: it
  needs a form token and session. The practical model is a content type
  (occupations, programs) with references to skill terms, ranked by overlap with
  the selected set. Treat that as inference, not verified behaviour.

### Known quirks in the source data

- `Customer Service` (Business, id 104) and `customer service` (Human, id 191)
  are separate terms with the same label in different cases.
- Several near-duplicates exist as distinct terms: `PPC` / `Pay per Click (PPC)`,
  `AdWords` / `Google Ads`, `App Store (IOS)`.
- Ids are Drupal term ids, not a designed identifier scheme; they are stable only
  while the site keeps its vocabulary.

## Categories

| Category | Skills |
|---|---:|
| Business | 59 |
| Certification | 19 |
| Data | 30 |
| Design | 11 |
| Human | 39 |
| Industrial | 13 |
| Infrastructure | 60 |
| Other | 108 |
| Programming | 37 |
| Project | 8 |
| Tools | 67 |
| **Total** | **451** |

`Other` is the catch-all: agriculture, life sciences, physics, trades, and
safety, alongside a few technical terms.

## How it relates to the OCR competency taxonomy

The platform taxonomy is `platform/backend/app/data/competency-taxonomy.yaml`:
**16 domains, 241 competencies** (the "Current state" table in
[COMPETENCY-FRAMEWORK.md](../COMPETENCY-FRAMEWORK.md) still says 212 — that
number is stale and should be corrected on the next pass).

These are different kinds of vocabulary. ICTC lists **labour-market skills**
(broad, tool- and task-shaped, across the whole digital economy). OCR lists
**observable cybersecurity competencies** (narrow, verb-shaped, with proficiency
levels and evidence). Lexical overlap is weak: only **5 of 451** labels match an
OCR competency name exactly.

| Exact match | OCR competency |
|---|---|
| DHCP | NET-020 DHCP |
| Trunking | NET-009 Trunking |
| critical thinking | PROF-004 Critical Thinking |
| presentation skills | PROF-005 Presentation Skills |
| time management | PROF-007 Time Management |

A loose matcher finds 42 of 451, but roughly half of those are false positives
("International Ethics" matching NAT, "empathy" matching PAT). **Do not
auto-map.** The useful crosswalk is conceptual and human-curated.

### Curated category crosswalk

| ICTC category | OCR coverage | OCR domains / notes |
|---|---|---|
| Infrastructure | **Strong** | NET, LIN, WIN, CLD, APPSEC; the core of the catalogue |
| Programming | Partial | WEB, APPSEC, AI; language teaching is incidental to security labs |
| Tools | Partial | Wireshark, Splunk/KQL, Docker, Kubernetes, PowerShell, Git, Defender; many commercial tools are not taught |
| Data | **Weak** | SIEM log data and KQL only; no SQL, BI, warehouse, or analytics curriculum |
| Project | Partial | Agile/Scrum appear in course structure, not as assessed competencies |
| Human | Partial | PROF-CORE covers critical thinking, communication, time management; not the full 39 |
| Certification | Weak | NICE and vendor cert alignment is documented, but cert prep is not curriculum |
| Business | Weak | Governance, risk, privacy map to governance docs, not learner competencies |
| Design | Weak | UX/design thinking is not in the cyber tracks |
| Industrial | Partial | OT domain covers ICS/SCADA concepts; welding, electrical, and trades are out of scope |
| Other | Weak | Agriculture, life sciences, physics, and trades are out of scope |

### High-confidence skill mappings

| ICTC skill | OCR competency |
|---|---|
| Active Directory | WIN-009, WIN-014, WIN-022 |
| Azure | CLD-001 to CLD-010 |
| Cloud Security | CLD-010 Cloud Threat Detection |
| Docker / Kubernetes | APP-015, APP-017, APP-018 |
| CI/CD | APP-012 Secure CI/CD Pipelines |
| Linux | LIN domain (25 competencies) |
| Windows | WIN domain (28 competencies) |
| DHCP / DNS | NET-020, NET-021 |
| MITRE ATT&CK | TH-007 MITRE ATT&CK Mapping |
| Intrusion Detection | TH-008 Detection Rule Development |
| Security Information and Event Management (SIEM) | SIEM-001 to SIEM-006 |
| Security Operations Center (SOC) | SOC-001 to SOC-005 |
| Penetration Testing | WEB-VULN, NET-ANALYSIS (partial: no dedicated exploitation domain) |
| Machine Learning / Deep Learning | AI-001, AI-002 (AI security framing, not ML engineering) |
| Information Privacy | Governance docs; not a learner competency |
| NIST Cybersecurity Framework | Governance docs; not a learner competency |

### What each side lacks

- **ICTC lacks cyber depth**: no packet analysis, no malware analysis, no memory
  forensics, no detection engineering, no exploit development, no NICE work-role
  mapping. `EnCase Endpoint Security` is the only forensics tool listed.
- **OCR lacks labour-market breadth**: no SQL/BI/warehouse, no business or
  finance, no design, no trades, and no certification-prep pathway.

The pairing is therefore complementary: ICTC supplies the broad vocabulary a
learner recognises from job postings, OCR supplies the assessed cyber
competencies underneath it.

## How to use this

1. **Career matching (learner-facing).** Map an OCR competency profile to ICTC
   skills to suggest adjacent roles, the same job the ICTC tool does. Keep it
   inside the learner experience: the non-negotiable is **no employer or
   recruiter view and no public learner profile**, so this is a suggestion
   surface, not a hiring artifact.
2. **Transcript vocabulary.** Print the ICTC skill label next to the OCR
   competency on transcripts and capstone exports, with the OCR competency id as
   the stable identifier.
3. **Funding evidence.** The crosswalk demonstrates external standards alignment
   for a CanCode or CyberTitan conversation, without claiming an accreditation.

## Refresh

The page is rendered HTML, so re-run the parser when ICTC changes its vocabulary:

```powershell
# save the page, then run the parser from the workspace root
.venv\Scripts\python.exe ..\analysis\ictc-skills-mapping\extract_skills.py
```

Verify the counts (currently 11 categories / 451 skills) before trusting a diff.
