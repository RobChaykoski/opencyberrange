# Professional scenario standard

Every exercise, workbook, and task is written as **work**, not as a game. The
language, the scenario, and the deliverable should be recognisable to an
employer, because the learner is practising the job, not a genre.

## The standard

1. **A real organisation with a real constraint.** Fictional name is fine;
   invented stakes are not. State the business, the function, the scope, and the
   authorisation.
2. **A role and a work product.** The learner acts as an analyst, administrator,
   responder, or reviewer, and produces something a team would use: an asset
   record, a finding, a timeline, a detection, a remediation plan.
3. **Professional vocabulary.** Use the terms the profession uses in a workplace:
   scope, evidence, indicator, root cause, containment, control, residual risk.
   Avoid genre language (pwn, owned, root the box, cyber warrior, ninja).
4. **The validation token is explained as such.** A flag is an internal check
   that the evidence is real, not the point of the exercise. Say so in the brief.
5. **Constraints are explicit.** Time, access, authorisation, and what is out of
   scope. Real work has all four.
6. **The evidence matches the deliverable.** If the job would file a finding,
   the exercise produces a finding, not a screenshot.
7. **No glorified illegality.** The scenario never rewards unauthorised access;
   it rewards authorised assessment, detection, and response.
8. **A named next action.** The work ends with a decision, a recommendation, or a
   handover — the way real work ends.

## Before and after

| Avoid | Use |
|---|---|
| “Pwn the box and grab the flag.” | “Assess the exposed service within the authorised scope; record the evidence and submit the validation token when the assessment is complete.” |
| “You are an elite hacker.” | “You are the analyst assigned to the client’s external assessment.” |
| “Hack the admin panel.” | “Test authentication and authorisation on the administrator interface; document any finding with reproduction steps.” |
| “Root the server.” | “Determine whether the service account can escalate privileges, and record the path and its evidence.” |
| “Destroy the target.” | “Demonstrate the impact of the finding within the agreed scope and recommend a control.” |

## Workbook and task rules

- Open with the business context and the authorisation, not the tool.
- State the deliverable before the steps.
- Every step says what to observe and what to record.
- Hints point to the concept, not the command.
- The reflection asks what a reviewer would ask: what does the evidence prove,
  what does it not prove, what would you do next.
- Screenshots show the current interface and are readable.

## Review checklist (per lab)

- [ ] Named organisation, function, and authorisation.
- [ ] Learner role and deliverable stated in the first screen.
- [ ] Task verbs are professional (“assess”, “verify”, “document”, “contain”).
- [ ] No genre or gamified language in titles, briefings, or hints.
- [ ] The flag is described as a validation token, not the objective.
- [ ] Scope, time, and out-of-scope are explicit.
- [ ] Evidence matches what the role would actually produce.
- [ ] Ends with a decision, recommendation, or handover.

## Migration order

Rewrite in this order, because these carry the most learner attention:

1. the ten labs in the curriculum revision plan;
2. the six assessment labs (midterms, capstones, CTFs);
3. the connected campaign (19 labs);
4. the remaining catalogue as each lab is next touched for content review.

New or edited labs must meet this standard before merge. Existing labs are
tracked as a content backlog, not silently accepted.

## Relationship to other rules

- `LANGUAGE-FOR-LEARNING.md` governs plain language and reading level.
- `INCLUSIVITY-SAFETY-AUDIT.md` governs representation and safety.
- This standard governs **register and realism**: does this read like the job?

A lab can be plain, inclusive, and still sound like a game. This is the rule
that stops that.
