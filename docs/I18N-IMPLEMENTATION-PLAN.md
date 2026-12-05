# i18n implementation plan: en-CA source, fr-CA target

| | |
|---|---|
| Status | **Draft plan** — agreed direction, no code changed |
| Depends on | [Language and localization](LANGUAGE-AND-LOCALIZATION.md) (the scope contract) |
| Toolchain | [Localization pipeline](LOCALIZATION-PIPELINE.md) (Weblate, MT policy, layout) |
| Verified against | `5.65.0` / `4b65dd83` on 5 December 2026 |
| Target | Release 6 localization wave |

This page is the engineering plan behind the scope contract. It records the
current state, the decisions, the order of work, and the tests that prove each
step. The contract says *what* ships; this says *how*.

## Verified current state

| Thing | State |
|---|---|
| Bare-string gate | `npm run check:i18n` → `scripts/check-ui-strings.mjs` |
| ESLint rule | `vue/no-bare-strings-in-template` set to **warn** |
| Baseline | **5,851 strings across 120 files** (`scripts/ui-string-baseline.json`) |
| Largest files | `Admin.vue` 1,062 · `InstructorPanel.vue` 307 · `SecurityCenter.vue` 193 · `Profile.vue` 190 · `TrackDetail.vue` 190 |
| `vue-i18n` | **Not installed** |
| Locale catalogues | None (`src/locales/` does not exist) |
| Backend locale tree | None (`app/locales/` does not exist) |
| Backend text sources | `app/services/mail.py`, `pdf_report.py`, `report_pdf.py`, inline security-event text |
| Glossary | `curriculum-glossary.yaml`, now with `fr` labels and `fr_status` for 25 core terms |

The documentation previously said 4,964 strings across 96 files. The baseline has
grown; use the file, not the prose, as the source of truth.

## Decisions

1. **`en-CA` is the source locale.** Keys are authored in English and never
   generated from French.
2. **`fr-CA`, not `fr-FR`.** Quebec conventions: *courriel*, *clavardage*, and
   the spacing rules before `:` `;` `?` `!`.
3. **Resolution order:** stored user preference → `Accept-Language` → `en-CA`.
   A stored preference wins even when the browser disagrees.
4. **Two layers, never mixed.** UI chrome lives in `src/locales/*.json`.
   Course prose stays in the MkDocs workbook (`mkdocs-fr-*.yml`). A lab
   definition never contains a translation key.
5. **Formatting through `Intl`**, not string templates: `Intl.DateTimeFormat`,
   `Intl.NumberFormat`, `Intl.RelativeTimeFormat`, `Intl.ListFormat`.
6. **Glossary before strings.** `curriculum-glossary.yaml` is the term authority;
   a translator who disagrees with it changes the glossary first. Imported
   security vocabulary lives in `glossary/`.

## Second target language: Spanish

Spanish is **not scoped** for the same wave. The glossary already carries neutral
Spanish labels for the 33 platform terms, which keeps the option open, but three
questions must be answered before any Spanish UI string is authored:

1. **Which locale ships first — `es-419` (neutral Latin American) or `es-US`?**
   They differ in address form and vocabulary. Picking neither is a decision to
   stay English, not neutrality.
2. **Which source wins on conflict?** Microsoft es-US style guide for UI,
   Digital.gov for government conventions, FundéuRAE for new technology terms.
3. **Does course prose get a Spanish edition at all?** The French plan already
   separates chrome from content; Spanish must inherit that split, not blend it.

Do not start Spanish UI translation before question 1 is settled. A mixed
`es-419`/`es-US` interface reads as machine translation even when every term is
correct.

## Key naming

```text
<area>.<component>.<key>
catalog.filters.apply
lab.launch.confirm
errors.consent.revoked
```

Rules:

- Keys describe meaning, not English text (`catalog.empty`, not
  `noLabsFoundHere`).
- No sentence fragments assembled in code. Use one key per rendered sentence.
- No HTML inside a key. If a sentence needs a link, split the key and compose in
  the template.
- Plural forms use the vue-i18n plural syntax, not manual `count === 1` branches.
- Interpolations are named (`{count}`, `{name}`), never positional.

## Order of work

| Phase | Scope | Exit test |
|---|---|---|
| 0. Glossary | `fr` labels and `fr_status` on the 25 core terms | Generator output unchanged; terms reviewed |
| 1. Scaffolding | Install `vue-i18n`, add `en-CA` catalogue, resolution order, `Intl` helpers, one converted component as the reference | Locale switch persists across reload; `check:i18n` still passes |
| 2. Learner surfaces | Home, catalogue, lab launch, errors, profile — highest learner impact first | Every converted file's baseline drops to 0 |
| 3. Instructor surfaces | Instructor panel, analytics, reporting | Baselines drop; no layout break at 130% string length |
| 4. Admin | `Admin.vue` last, tied to the tab extraction work | Baseline drops as tabs become components |
| 5. Backend text | `mail.py`, `pdf_report.py`, `report_pdf.py`, security events | A `fr-CA` recipient receives a French email and PDF with the same facts |
| 6. Content | Per-locale MkDocs build of the Beginning pathway first | French workbook builds; `wikiAuth` still gates paths |

Admin last is deliberate: it is the largest file, it is being split anyway, and
extracting strings from a component that is about to move wastes the work.

## Gate changes

The existing ratchet already fails CI when a file grows. Add three checks:

1. **Key parity.** Every key in `en-CA` exists in `fr-CA`, or is listed in
   `src/locales/fr-CA.pending.json` with an owner. Publication fails while a
   learner-facing key is pending.
2. **Pseudo-locale test.** A generated `en-XA` catalogue (accented, +30% length)
   renders without overflow or clipped buttons.
3. **Severity.** Move `vue/no-bare-strings-in-template` from `warn` to `error` for
   `src/locales/**` and newly converted components, keeping the baseline for the
   rest. Do not raise the baseline to make a feature fit.

### Baseline exceptions

| File | Strings | Owner | Migration path |
|---|---:|---|---|
| `CommunityEventsCalendar.vue` | +6 (19 → 25) | Learner experience | `catalog.events.*` keys when learner surfaces are converted (phase 2) |

The increase is the upcoming highlight and past-event archive. No locale
catalogue exists yet, so the strings cannot be extracted; the baseline update is
the reviewed exception, not a precedent for growth.

## Acceptance tests

- Switching language persists after reload and after logout.
- `Accept-Language: fr-CA` selects French on first visit; `en-US` selects English.
- Dates, times, numbers, and relative times change with the locale.
- A French page renders with no mixed-language navigation.
- Email and PDF are French for a French recipient, English for everyone else.
- Error responses carry the stable `X-Error-Code`; the UI translates the code,
  not the English `detail` string.
- No screen-reader regression on the converted pages.

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| French text is 15-20% longer | Pseudo-locale test; flexible layouts; no fixed-width buttons |
| Silent drift between glossary and UI | Key parity check; glossary review before each translation pass |
| Translating a moving target | Convert learner surfaces first; Admin last |
| Backend strings duplicated in three files | One `app/locales/` dictionary keyed by message id, shared by mail and PDF |
| Course prose leaking into UI JSON | Review rule: a key that needs a paragraph is content, not chrome |
| Machine translation of course content | Forbidden by the contract; internal MT drafts require human review before publication |

## Legal note

Bill 96 (Charter of the French Language) and Law 25 (Quebec privacy) are cited in
planning discussions. This page is **not legal advice**. The obligations for
contracts, terms, privacy notices, and software offered in Quebec should be
confirmed with Quebec counsel and tracked in
[LEGAL-READINESS.md](LEGAL-READINESS.md), not assumed from this plan.

## Non-goals

- No second theme, layout, or CSS system for French.
- No locale-specific feature behaviour; the product is the same in both languages.
- No flags, credentials, or learner data in a translation string.
- No partial French UI shipped as "French support". A surface is translated or it
  is English; mixed chrome is worse than a documented gap.
