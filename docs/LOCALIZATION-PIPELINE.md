# Localization pipeline

| | |
|---|---|
| Status | **Proposed architecture** — tools evaluated, nothing deployed |
| Targets | `en-CA` (source), `fr-CA`, `es-US` or `es-419` (undecided) |
| Related | [i18n implementation plan](I18N-IMPLEMENTATION-PLAN.md), [glossary](../glossary/README.md), [language and localization](LANGUAGE-AND-LOCALIZATION.md) |

This page evaluates the proposed toolchain and records what to adopt, trial, or
defer. It is not a shopping list; each verdict names the reason and the exit
test.

## Goals and constraints

- **Self-hosted.** Learner content and UI strings never depend on a commercial
  translation service.
- **No learner data in any translation tool.** Only authored content and UI
  strings are translated. Names, submissions, and evidence never leave the
  platform.
- **Review before publication.** Machine translation may draft; a human approves.
- **One term authority.** OQLF/Termium/Fundéu terminology, recorded in the
  glossary, beats any translator's preference.
- **Community is plausible.** Educators and volunteers can contribute without
  touching code.

## Verdicts

| Tool | Verdict | Why |
|---|---|---|
| **Weblate** | **Adopt (phase 1)** | Git-native, self-hosted, per-component review, translation memory, glossary sync, and it understands JSON, YAML, and PO. It is the translation *management* layer, not a runtime. |
| **LibreTranslate** | **Trial (drafts only)** | Self-hosted and private, but output quality is not learner-facing. Use it to pre-fill a catalogue for a human to edit, never to publish. |
| **Argos Translate** | Optional | It is the engine under LibreTranslate. Adopt only if you need offline batch translation without the HTTP service. |
| **Bergamot** | Defer | Browser-side translation is elegant for privacy but adds a WASM bundle and a second MT path to maintain. No current requirement. |
| **Marian NMT** | Defer | Custom models need parallel corpora and GPU time. There is no corpus yet; revisit after two translated editions exist. |
| **GNU gettext** | Adopt for backend, not frontend | Good for Python messages and mail/PDF. The Vue app uses `vue-i18n` JSON; forcing both through PO adds a conversion step for no benefit. |
| **ICU MessageFormat** | Use where the runtime supports it | ICU handles plurals, gender, and select. `vue-i18n` has its own message syntax; do not claim ICU compliance where the runtime does not provide it. |
| **Coqui TTS** | Defer, licence check first | The company wound down in 2024 and the project is community-maintained; several voice models carry non-commercial terms. Audio is an accessibility feature, not a translation requirement. |
| **Whisper** | Defer, privacy review first | Useful for oral assessment, but it introduces recorded learner voice — a new personal-data class with retention and consent obligations. Not a localization tool. |

Two corrections to the common advice:

1. **gettext is not the source of truth for a Vue SPA.** `en-CA.json` is. PO is
   an interchange format for the backend and for translators who prefer it.
2. **ICU and `vue-i18n` are not interchangeable.** Pick the message format per
   runtime and keep the plural rules in one place; mixing them produces
   "1 laboratoires" bugs that reviewers miss.

## Reference layout

```text
glossary/                         # term authority (exists)
  README.md
  oqlf-securite-informatique.yaml
  curriculum-glossary.yaml        # trilingual platform terms

platform/frontend/src/locales/    # runtime catalogues
  en-CA.json                      # source of truth, authored
  fr-CA.json
  es-US.json

platform/backend/app/locales/     # mail, PDF, security-event text
  en.po
  fr_CA.po
  es_US.po

Workbook/                         # authored content, not string catalogs
mkdocs-fr.yml                     # per-locale wiki build
```

Content stays in authored editions. A lab scenario is prose with cultural
context, not a key; putting it in a catalogue is how the two drift apart.

## Phases

| Phase | Work | Exit test |
|---|---|---|
| 0. Vocabulary | Glossary complete for platform terms; OQLF cyber import done | 33 platform terms trilingual; 188 OQLF terms imported |
| 1. Catalogue | Extract learner surfaces to `en-CA.json`; add `vue-i18n`; resolution order | Every converted file's baseline is 0; locale switch persists |
| 2. Weblate | Deploy Weblate with three components (frontend JSON, backend PO, workbook per-locale), glossary sync, review roles | A translator can open a string, see the glossary term, and open a PR without touching Vite |
| 3. MT assist | LibreTranslate pre-fills a draft branch; CI marks machine-drafted strings | No string reaches `main` without a human approval recorded in Weblate |
| 4. Content | French Beginning pathway; then Spanish | French workbook builds; `wikiAuth` still gates paths |
| 5. Audio (optional) | TTS narration for accessibility, if requested | Voice licence cleared; no learner data in the pipeline |

## Privacy and security notes

- **Translation memory is a data store.** It accumulates content over time.
  Back it up with the platform, and do not put learner-authored text into it.
- **Weblate needs its own database, Redis, and backups.** It is another service
  to patch. Plan SSO through Authentik rather than a second password store.
- **Machine translation is an outbound call** if it is not self-hosted. With
  LibreTranslate self-hosted, content stays inside the deployment; verify the
  container has no egress.
- **Voice is biometric-adjacent.** Recorded learner speech needs explicit
  consent, retention limits, and an erasure path. Do not enable Whisper for
  assessment without that review.
- **Do not publish a machine-only translation.** A wrong term in a security
  exercise teaches the wrong concept.

## Open decisions

1. **`es-US` or `es-419`** before any Spanish UI is authored.
2. **Where Weblate runs.** It should not share the range host; a small separate
   host or the monitoring host is the better pattern.
3. **Who reviews French.** Community review is acceptable for UI chrome, not for
   legal text or learner-facing assessment wording.
4. **Which surfaces are translated first.** Learner home, catalogue, and errors
   before admin.
