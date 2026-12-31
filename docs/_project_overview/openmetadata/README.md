# OpenMetadata export

Status: **generated for release 5.65.103** from the repository's canonical
curriculum, assessment, competency, evidence, control, and data-dictionary
sources.

This folder is the publication-safe metadata bundle for OpenMetadata,
reporting, compliance mapping, and the policy context service. Regenerate it
with:

```bash
python scripts/export-openmetadata.py
python scripts/export-openmetadata.py --check
```

Do not hand-edit the generated JSON files. Change the canonical source and
regenerate.

## Files

| File | Purpose |
|---|---|
| [manifest.json](manifest.json) | Bundle version, product release, counts, privacy guarantees, source-file hashes, and output-file hashes |
| [classifications.json](classifications.json) | Classification/tag definitions and custom-property definitions for lab, workbook, contract, quiz, achievement, control, and data-dictionary assets |
| [glossary.json](glossary.json) | Glossary terms for competency domains, categories, 246 competencies, tracks, frameworks, controls, achievements, quiz pathways, and referenced NICE v2.2.0 components |
| [curriculum.json](curriculum.json) | Tracks, chapters, workbooks, learning competencies, framework map defaults/overrides, competency taxonomy, achievements, badges, and the curriculum manifest |
| [labs.json](labs.json) | One rich asset per lab: track, category, difficulty, duration, outcomes, prerequisites, competencies, evidence policy, contract status, NICE mapping, tester contract, workbook, controls, flag posture, tags, and coverage |
| [assessments.json](assessments.json) | Competency contracts, rubrics, question-bank metadata (no questions or answers), evidence-notebook opt-in/opt-out register, and tester-manifest summaries |
| [controls.json](controls.json) | OpenGRC Small Business Top 10 training-to-control proposal with mapped labs |
| [data-dictionary.json](data-dictionary.json) | Platform data tables and fields with description, purpose, processing authority, retention, access, exports, deletion outcome, and derived sensitivity indicators |
| [policy-context.json](policy-context.json) | `ResourceMetadata`-compatible policy context rows for labs, workbooks, manifests, contracts, quizzes, rubrics, tracks, achievements, controls, and data tables |
| [relations.json](relations.json) | Lineage and reporting edges: prerequisites, workbook and manifest links, competency weights, framework/NICE/control alignment, badges, and quiz-to-track coverage |
| [summary.json](summary.json) | Reporting aggregates by track, difficulty, category, evidence policy, flag posture, framework, and control |

## OpenMetadata mapping

Suggested mapping for ingestion:

- **Service:** `OpenCyberRange`
- **Database:** `curriculum`
- **Schema:** canonical track slug (`ai`, `linux`, `network`, `web`,
  `windows`, `space`, `vulnerability-management`, and the other 13 from
  `summary.json.byTrack`)
- **Table asset:** one lab per `labs.json` entry, named `<lab slug>` with
  `displayName`, `description`, owner, tags, and custom properties from
  `classifications.json.customProperties.lab`
- **Workbooks, contracts, manifests, rubrics, and quizzes:** link as related
  assets using their `resourceId` and the edges in `relations.json`
- **Glossary:** import `glossary.json` as an `OpenCyberRangeGlossary` with
  terms for competencies, frameworks, tracks, NICE components, and controls
- **Classifications/tags:** create the classifications in
  `classifications.json.classifications`, apply the `tagFQN` values on assets,
  and create the custom properties listed in `customProperties`
- **Data dictionary:** map `data-dictionary.json.tables` to database schemas
  and columns; each column carries the reviewed policy fields plus derived
  `classification`, `containsPii`, `containsSecrets`, and `publicationSafe`
  indicators for triage
- **Lineage:** use `relations.json` edges (`HAS_PREREQUISITE`,
  `HAS_WORKBOOK`, `HAS_ASSESSMENT_CONTRACT`, `HAS_TESTER_MANIFEST`,
  `COVERS_COMPETENCY`, `ALIGNED_TO_FRAMEWORK`, `MAPPED_TO_NICE`,
  `SUPPORTS_CONTROL`, `REQUIRES_LAB`, `VALIDATES_COMPETENCY`) as lineage or
  related-entity links

The bundle uses stable `resourceId` values in every file so a custom loader can
resolve assets without parsing display names. `fullyQualifiedName` and
`fqn` fields are included for OpenMetadata naming conventions.

## Compliance and privacy guarantees

- **No flag values or answer keys are exported.** Flag posture is represented
  only as `rotationMode`, `rotationSound`, `knownUnsoundBaseline`, and
  `effective` (`session_rotated`, `static`, or `static_fallback`).
- **No question-bank answers are exported.** Only pathway/exam/domain/track
  metadata and counts appear in `assessments.json`.
- **No learner records, credentials, secrets, or real infrastructure details
  are exported.** Lab descriptions and outcomes are synthetic teaching
  metadata. Any `OCR{...}` pattern is redacted before serialization and the
  exporter fails closed if a real flag value or answer-key pattern appears.
- **Policy context is explicit.** `policy-context.json` follows the
  `services/context-service` `ResourceMetadata` contract. Lab definitions,
  manifests, and question banks are marked restricted with
  `contains_assessment_answer_key=true`; workbooks are internal and
  publication-safe; contracts are confidential and not publication-safe.
- **No synchronous OpenMetadata call is introduced.** This is a static,
  reviewable export; the context service remains the cached policy view.

## Reporting examples

```bash
# Labs still pending a competency contract review, grouped by track
jq -r '.labs[] | select(.contract.reviewStatus != "reviewed")
       | [.track.slug, .name] | @tsv' labs.json

# Evidence-policy coverage and flag posture counts
jq '{evidence: .evidencePolicy, flags: .flagPosture}' summary.json

# Every lab mapped to an OpenGRC control
jq -r '.relations[] | select(.type == "SUPPORTS_CONTROL")
       | [.from, .to] | @tsv' relations.json

# Policy-context rows that are not publication-safe
jq -r 'to_entries[] | select(.value.publication_safe == false)
       | .key' policy-context.json | head
```

## Using `policy-context.json` with the context service

The context service accepts a JSON metadata file in fixture mode:

```bash
METADATA_MODE=fixture \
METADATA_FILE=/app/fixtures/metadata.json \
python -m uvicorn app.main:app --host 0.0.0.0 --port 8090
```

Point `METADATA_FILE` at a mounted copy of `policy-context.json` for a complete
resource map, or use the file as the payload for the normalized OpenMetadata
lookup adapter. See
[Metadata-driven policy context](../../METADATA-POLICY-CONTEXT.md).

## Derived indicators

The source data dictionary is authoritative. The `classification`,
`containsPii`, `containsSecrets`, and `publicationSafe` indicators in
`data-dictionary.json` are conservative heuristics for triage and must be
reviewed before being used as final policy labels. The reviewed `authority`,
`retention`, `access`, `exports`, and `onDeletion` values are copied verbatim
from the dictionary.
