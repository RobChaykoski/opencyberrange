# Glossary: Québec French terminology

Two files, two jobs. This page is the workflow, not a dictionary. The toolchain
that consumes these files — Weblate, machine-translation policy, and the
catalogue layout — is in the
[localization pipeline](../docs/LOCALIZATION-PIPELINE.md).

| File | What it is | Who owns it |
|---|---|---|
| `curriculum-glossary.yaml` | Platform and learning terms with English definitions and French labels. Generated into `Workbook/TERMINOLOGY.md` and the Manual glossary | Curriculum lead |
| `glossary/oqlf-securite-informatique.yaml` | 188 cybersecurity terms from the OQLF *Vocabulaire de la sécurité informatique*, with definitions and French variants | Translation lead |

## Sources, in priority order

| Source | Use | Link |
|---|---|---|
| OQLF Vitrine linguistique (GDT + BDL) | Primary authority for Québec terminology and usage | <https://vitrinelinguistique.oqlf.gouv.qc.ca/> |
| OQLF *Vocabulaire de la sécurité informatique* | Cybersecurity terms; already imported | <https://www.oqlf.gouv.qc.ca/ressources/bibliotheque/dictionnaires/vocabulaire-securite-informatique.aspx> |
| OQLF *Vocabulaire de l'informatique judiciaire* | Forensics, evidence handling, incident response | Next import |
| TERMIUM Plus | Federal usage and second opinion, especially standards language | <https://www.btb.termiumplus.gc.ca/> |
| BDL | Writing naturally: anglicisms, grammar, workplace phrasing | <https://vitrinelinguistique.oqlf.gouv.qc.ca/> |
| Microsoft Spanish (US) Style Guide | Primary authority for Spanish UI and technical text | <https://learn.microsoft.com/es-mx/style-guide/welcome/> |
| Digital.gov Spanish Language Style Guide | U.S. government Spanish conventions and IT terminology | <https://digital.gov/resources/spanish-language-style-guide-and-grammar/> |
| FundéuRAE | Modern technology usage where RAE has no settled term | <https://www.fundeu.es/> |
| IATE | EU privacy, AI-regulation, and governance terminology | <https://iate.europa.eu/> |

When two sources disagree, OQLF wins for Québec-facing content and the Microsoft
style guide wins for U.S. Spanish UI. Record the disagreement in the term entry
rather than silently picking one.

## Platform term schema

```yaml
- term: Flag                # English source term, as used in code and UI
  fr: "indicateur de réussite"
  fr_status: review         # aligned | review | proper noun | domain term
  es: "Indicador de validación"
  es_status: review
  definition: "..."         # English definition, learner-facing authority
```

| Status | Meaning |
|---|---|
| `aligned` | Attested by the source for that language; safe to use |
| `review` | Proposed rendering; needs a translator's sign-off before publication |
| `proper noun` | Never translated |
| `domain term` | Industry keeps the English word in that market |

Current platform coverage: **33 terms**, trilingual. `Flag`, `Flagship role`,
`Challenge`, `Achievement`, and `Transcript` still need review in French;
`Track`, `Target`, `Flagship role`, `Confidence`, `Remediation`, `Rollback`,
`Flag`, `Achievement`, and `Transcript` still need review in Spanish.

## Spanish: one target, not three

There is no single "Spanish". The realistic targets are:

| Locale | What it sounds like | Where it fits |
|---|---|---|
| `es-419` (neutral Latin American) | Avoids regionalisms; *computadora* vs *ordenador* still a choice | Broad Latin American reach |
| `es-US` | U.S. Hispanic conventions, Microsoft and Digital.gov style | U.S. schools and districts |
| `es-ES` | Spain usage (*ordenador*, *vosotros*) | Not planned |

The glossary uses neutral vocabulary that reads correctly in both `es-419` and
`es-US` (*laboratorio*, *ejercicio*, *certificado*, *evidencia*), and avoids
region-locked choices. **Open decision:** which locale ships first. This is
recorded in the [i18n plan](../docs/I18N-IMPLEMENTATION-PLAN.md) and should be
settled before UI strings are translated, not after.

## Security vocabulary schema

```yaml
- id: 27
  fr: "cyberattaque"
  fr_variants: ["attaque informatique"]
  en_note: "cyberattack"     # OQLF "anglais" line, kept verbatim
  definition_fr: "..."
  notes_fr: "..."
```

`en_note` is the raw OQLF English line. The PDF does not delimit alternatives,
so it is a matching aid, never UI text. Do not split it into a fake term list.

## Workflow for a new string

1. Find the English term in the source string.
2. Search the Vitrine linguistique for the concept, not the literal word.
3. If a fiche exists, copy the preferred term and variants, and record the fiche
   URL in the commit message.
4. If no fiche exists, propose a rendering and mark it `review`. Do not invent
   authority.
5. Add or update the entry **before** the UI string changes, so review and
   translation happen against a stable term.
6. Regenerate the derived docs: `python scripts/generate-curriculum-docs.py`.

## Rules

- Preferred term first; variants only when the preferred term does not fit.
- One concept, one entry. Do not create a second entry for a plural or a verb
  form of the same term.
- Never machine-translate learner-facing prose. Machine output can seed an
  internal draft, but a human reviews before publication.
- Never put a flag, credential, or learner identifier in a glossary example.
- Record the source and retrieval date for imported vocabularies. The OQLF
  updates its PDFs; re-check the version before a translation wave.
- Attribute OQLF material when it is reproduced, and check the OQLF terms of use
  before redistributing a vocabulary outside the project.

## Coverage and the road to 1,000 terms

The 1,000-2,000 term target in the localization plan is reachable, but not by
bulk import:

| Step | Terms | Status |
|---|---:|---|
| Platform and learning terms | 33 | done |
| OQLF cybersecurity vocabulary | 188 | imported |
| OQLF forensics vocabulary | ~150 est. | next |
| OQLF AI, cloud, and software vocabularies | ~400 est. | after that |
| Project-specific lab vocabulary (tools, commands, artefacts) | ~300 | authored, not translated |

Two cautions. First, a term that is imported but never reviewed is worse than a
missing term, because it looks authoritative. Second, the project vocabulary is
the part no dictionary can supply: `RangeBox`, track names, and lab artefacts
need decisions, not lookups.

## Rebuilding the imported file

The parser and the source PDF live outside the repository, in the workspace
`analysis/glossary/` folder. To refresh:

1. Download the current PDF from the OQLF link above.
2. Extract text and run `parse_oqlf.py` (kept with the source material).
3. Verify the count (currently 188) and spot-check definitions for page-header
   leakage before committing.
