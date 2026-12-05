# Plain-language glossary

Technical terms stay in the API, the database, and the code. This page is the
translation layer for learner-facing copy and instructor speech, so we stop
saying "competency" to a person who wants to know what they learned.

| Technical term | Say this to learners | Say this to instructors |
|---|---|---|
| RangeBox | **Lab workspace** | Learner desktop |
| Lab session | **Active exercise** | Running session |
| Competency | **Skill demonstrated** | Assessed competency |
| Evidence | **Proof of learning** | Evidence artifact |
| Flag | **Completion code** | Flag |
| Track | **Pathway** | Track |
| Hint | **Clue** | Hint ladder |
| Rubric | **Marking guide** | Rubric |
| Capstone | **Final project** | Capstone |
| Unmeasured | **Not enough evidence yet** | Unmeasured |
| Cohort suppression | **Too few learners to report** | Suppressed cohort |
| Session expiry | **Time limit reached** | Session TTL |

## Rules

1. **Never rename identifiers.** `RangeBox`, `competency_id`, and `flag` are API
   and schema names. The translation is copy, not code.
2. **One term per audience.** A learner sees "lab workspace" everywhere; a
   developer sees `RangeBox` everywhere. Mixing them in one sentence is worse than
   either.
3. **Keep the CTF term where it is the domain.** "Flag" is what learners will meet
   in other ranges; introduce it once, then use "completion code" if the audience
   is non-technical.
4. **Do not soften the assessment.** "Proof of learning" is friendlier than
   "evidence", but it is still graded. Say so.
5. **Translate after the French/Spanish wave, not before.** A plain-language term
   with no glossary entry in French becomes a second translation problem.

## Where the translation applies

| Surface | Status |
|---|---|
| Instructor materials and this documentation | Use the plain term |
| Workbook prose | Use the plain term where it helps; keep technical terms in walkthroughs |
| UI labels | **Unchanged for now**; the i18n wave will extract and can adopt these |
| API responses and audit records | Technical terms, always |

## Why this matters for adoption

A director reading "competency evidence" stops reading. The same director reading
"proof of learning, marked against a guide" understands the product. The
underlying object is identical; only the sentence changed.
