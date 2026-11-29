# An adaptive platform

OpenCyberRange already supports more than one kind of learning: guided labs,
campaigns, capstones, quizzes, workbooks, research, and evidence review. If the
content model is plural, the platform must also be able to change with the
society and the profession it teaches.

That is a design requirement, not a future nice-to-have. Cybersecurity in 2030
will not use the same role names, the same threat vocabulary, or the same
assessment assumptions as 2026. A platform that hard-codes today's answers
becomes a museum.

## Stable primitives, changing vocabularies

| Stable (do not churn) | Changes (version it) |
|---|---|
| learner, evidence record, artifact, assessment, consent, review | domain and pathway names |
| competency **ids** | competency names, definitions, mappings |
| artifact types and state entities | campaign stories and stage names |
| verification levels | archive titles and 2040 language |
| consent and retention rules | role and job-title references |
| transcript schema version | threat catalogues and technique mappings |

The stable layer is what makes evidence comparable across years. The changing
layer is what keeps the teaching relevant.

## Rules

1. **Version every vocabulary.** Taxonomy, registry, campaign manifests,
   competency contracts, and transcripts carry a version. A transcript records
   the version it was issued under.
2. **Never reuse an id.** Rename the name, deprecate the id, keep the history.
   An old evidence record must still resolve to something explainable.
3. **Deprecate, do not delete.** A retired pathway or term stays in the archive
   with a date and a successor. Deleting it silently rewrites someone's history.
4. **Content types are pluggable.** A new format (mission, simulation, case
   study, research task) declares its artifact types, state fields, and
   assessment method; it does not require a schema change to the learner or the
   evidence record.
5. **Institutions own local names.** A pathway may be called what the institution
   calls it; the global id stays stable.
6. **Change is reviewed, not released ad hoc.** Vocabulary changes pass the same
   review as content: a signed contract for competency changes, a documented
   rationale for role or archive language.

## The societal review

Once a year, before the major release, review the platform against the world it
teaches:

- Are the role names and pathways still how practitioners describe the work?
- Has the threat vocabulary shifted (new techniques, retired ones, renamed
  frameworks)?
- Does any scenario rely on a cultural reference, stereotype, or era-specific
  assumption that no longer holds?
- Are the assessment methods still credible (flag, artifact, rubric, capstone)?
- Do the archive and graduation language still make sense to a reader in that
  decade?

Record the answers with the release. A "no change" answer is a valid outcome;
an unreviewed year is not.

## How change reaches learners

```
proposal → review → version bump → migration/deprecation note → release
```

- **Proposal** can come from staff, graduates, or the community (the Builder and
  Mentor paths).
- **Review** checks accuracy, inclusivity, and whether the change invalidates
  existing evidence.
- **Version bump** updates the vocabulary file, not code.
- **Migration note** tells learners what changed and why, in plain language.
- **Release** is signed, so the change is attributable.

## What must never adapt

- Consent, retention, and deletion rules do not loosen because practice changes.
- Evidence integrity does not change to fit a new content format.
- No public ranking, however the profession measures status.
- Minors' protections are not subject to fashion.

## Consequences

- Adding a content type is a configuration and review exercise, not a rewrite.
- Old transcripts remain meaningful because they cite the version they used.
- The archive can describe a 2027 learner in 2040 language without falsifying
  the record.
- The platform can follow the profession without chasing every trend.
