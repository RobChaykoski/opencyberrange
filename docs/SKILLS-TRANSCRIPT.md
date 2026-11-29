# Skills transcript: the employer-facing record

The learner's journey is **their interpretation**. The archive voice, the hero's
journey, the reflections, and the 2040 narrative belong to the learner and are
theirs to keep, edit, or share.

An employer needs something different: a short, verifiable record of what was
demonstrated, by what evidence, and who stands behind it. That is the **skills
transcript**, and it contains no lore.

## Two artefacts, one evidence base

| | Your journey | Skills transcript |
|---|---|---|
| Audience | the learner | an employer, institution, or assessor |
| Voice | interpretive, first person | factual, third person |
| Contents | narrative, reflections, confidence, archive path, badges | competencies, evidence counts, assessment method, dates, verification |
| Control | learner-owned, editable | generated from verified evidence, signed by the issuer |
| Contains lore | yes | no |

Both are generated from the same evidence records. The transcript never invents
a fact the evidence does not contain, and the journey never claims a
verification the transcript cannot prove.

## What the transcript contains

1. **Holder** — name or pseudonym, as the learner chooses to present.
2. **Programme** — pathway, institution, dates.
3. **Competencies** — id, name, demonstrated level, number of accepted evidence
   records, and the assessment methods used (automated, instructor review,
   artifact rubric, capstone).
4. **Assessments** — capstone and exam results where the institution requires
   them, with pass/fail and date.
5. **Verification** — issuer, signer role, issuance date, evidence-set hash,
   transcript version, and a verification URL or reference the recipient can
   check.
6. **Limits** — what the record does not cover (for example: labs completed
   outside the programme, self-study, or unverified answers).

## What the transcript must not contain

- reflections, confidence ratings, or the archive narrative;
- badges, streaks, or gamification;
- raw answers, reviewer notes, or lab content;
- any data the learner has not consented to share for this purpose;
- comparative ranking or percentile.

## Privacy and control

- Generating a transcript is an explicit learner action for a stated purpose
  (`portfolio_publication` or an institutional record purpose), checked against
  the course consent like every other export.
- The learner chooses whether their name, a pseudonym, or an identifier appears.
- A withdrawn consent stops future transcripts; previously issued transcripts
  remain verifiable but the learner can ask the issuer to revoke them.
- The evidence set is hashed so a transcript can be checked without exposing the
  underlying records.

## Verification model

The transcript is only worth something if a recipient can check it. Three
levels, in order of strength:

1. **Institution-signed** — the institution signs the transcript with its key;
   the recipient verifies against the published key.
2. **Platform-signed** — signed with the platform release key, stating the
   institution and programme.
3. **Unsigned reference** — a hash and verification URL only; weakest, and
   labelled as such.

An unsigned transcript must say so; it must never look like a credential.

## Implementation notes

- Reuse the evidence export projection (`export_payload`) and the consent check;
  do not build a second evidence path.
- Add a transcript projection that groups by competency rather than by record.
- Keep the schema in `skills-transcript.schema.json`; the narrative is not part
  of it.
- The archive may link to a transcript, but the transcript never links back to
  the narrative.

## Release boundary

- **Pilot 2:** nothing. The pilot measures onboarding.
- **Release 7:** learner journey page and the institution-signed transcript.
- **Later:** employer verification portal and revocation.
