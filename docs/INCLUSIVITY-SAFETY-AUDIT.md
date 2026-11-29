# Inclusivity, safety, and content audit

Run before every major release and annually. Score each line 0–5 (0 critical,
5 exemplary). A release does not proceed if any critical failure exists: hate
speech, discriminatory content, real personal data, encouragement of illegal
activity, or instructions that target real systems.

## Release gate

Three questions must be answered **yes** by a human reviewer:

1. Could a complete beginner from any background feel welcome here?
2. Could an educator confidently deploy this in a classroom?
3. Would we be comfortable seeing this content quoted publicly by media or an
   institutional partner?

## Automated (CI)

`python scripts/check-inclusive-language.py --summary` scans lab scenarios,
workbooks, competency/achievement data, front-end copy, and flag values for
terms the checklist asks us to avoid (`ninja`, `guru`, `rockstar`, `warrior`,
`savage`, `elite`, `whitelist`, `blacklist`, and similar). An exception must be
recorded with a reason in the script, so every allowance is a reviewed decision.

Existing checks that support the gate:

- `scripts/audit-publication.py` — real hostnames, PII, and answer keys in
  tracked files.
- `scripts/audit_flag_exposure.py` — flags exposed outside the intended path.
- `scripts/check-links.py` — navigation and documentation integrity.
- The i18n string budget — new UI copy is visible in review.

## Manual review

| Area | What to verify |
|---|---|
| Language | "learner/student/participant" rather than slang; no gendered assumptions; acronyms defined; plain instructions; steps numbered; success criteria explicit |
| Scenarios | fictional organizations; behaviour-based threat descriptions; no ethnicity, nationality, religion, or gender tied to wrongdoing; small business, public sector, healthcare, education, non-profit, manufacturing, and critical infrastructure all represented |
| Offensive content | no profanity, sexual references, hate speech, political slogans, or extremist references in titles, badges, achievements, or lore |
| Youth content | legal use, authorization, responsible disclosure, and defence-first framing explicit; no glamorized criminality |
| Exercise safety | fictional and isolated targets; ethics and legal notice in the introduction; instructions prohibit use against real systems |
| Achievements and Cyber DNA | names describe contribution, not superiority; no ableist, military-glorification, or ranking language; identities express different strengths, not better people |
| Accessibility | colour is never the only signal; WCAG AA contrast; alt text; icons labelled; long instructions sectioned; hints optional; layouts consistent |
| Recognition | no public ranking or score comparison; opt-out; effort, growth, persistence, and collaboration celebrated alongside completion |
| AI content | at least 10% spot check per release for hallucinated facts, bias, untested commands, and invented flags |
| Sample data | no real PII, students, or trademarks; fictional domains and organizations |
| Reputation | read the material as a parent, school board, administrator, journalist, or sponsor would |

## Record

Keep the completed checklist with the release deliverables, including the three
reviewer answers and every automated exception. A finding is closed only when
the wording changed or an allowance was recorded with a reason.
