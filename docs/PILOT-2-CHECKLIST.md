# Pilot 2 one-page readiness checklist

Print or copy per pilot. Record the sign-off with the release.

Pilot: ____________________  Dates: ______________  Version: __________
Pilot lead: ____________________

## 0. Pre-pilot setup

- [ ] Pilot environment deployed
- [ ] Database backup taken and restore tested
- [ ] Rollback plan and images documented
- [ ] Monitoring and error logging enabled
- [ ] Email delivery tested; TLS certificates valid
- [ ] Registration enabled; test accounts and participant list ready
- [ ] Invitation email and support contact prepared
- [ ] First lab independently verified: flags, hints, workbook, screenshots,
      timings
- [ ] Lab images rebuilt for every lab changed in this release; the workbook
      renders styled and pasted commands are not blocked
- [ ] Every manual run recorded in `docs/human-verification.yaml`; a refused
      correct flag treated as a defect, not a pass
- [ ] Onboarding instructions, consent, observer form, and issue form ready
- [ ] **Stuck? Ask for help** visible in the exercise workspace; a test ticket
      appears in Admin → Platform settings → Support and can be claimed and
      resolved
- [ ] Manual and learner-facing pages reflect this release; screenshots are
      current (`docs/MANUAL-SCREENSHOTS.md`)
- [ ] Registration, launch, flag, completion, and survey timestamps captured
- [ ] No open critical defects; accessibility, inclusivity, and security reviews
      complete

**Rule before opening registration:** a brand-new account, created by someone
unfamiliar with OpenCyberRange, must register, launch the first lab, find the
workbook, obtain the first flag, and submit it in under 15 minutes without
administrator intervention. If that fails, the pilot would measure onboarding
friction rather than the platform.

## 1. Participant readiness

- [ ] 5–10 complete beginners
- [ ] 5–10 IT/development learners
- [ ] 3–5 cybersecurity learners
- [ ] At least a few participants do not know the pilot lead
- [ ] Participants can test independently

## 2. First-lab success

- [ ] Registration succeeded
- [ ] Login succeeded
- [ ] First exercise located
- [ ] Workbook located
- [ ] Lab launched
- [ ] First flag identified
- [ ] Flag submitted
- [ ] Exercise completed

Targets: ≥95% registration, ≥90% launch, ≥80% completion, ≥80% within 15
minutes, ≥70% without assistance.

## 3. Lab quality (every pilot lab)

- [ ] Learning objectives present
- [ ] Instructions tested
- [ ] Screenshots current
- [ ] Commands verified
- [ ] Flags obtainable
- [ ] Flag validation tested
- [ ] Expected results documented
- [ ] Estimated times reviewed

## 4. Platform reliability

- [ ] Registration tested
- [ ] Email verification tested
- [ ] Lab launch tested
- [ ] Workbook access tested
- [ ] Flag submission tested
- [ ] Achievement tracking tested
- [ ] Progress tracking tested

Targets: no critical defects, no data loss, no broken labs, availability ≥99%.

## 5. Accessibility and inclusion

- [ ] Inclusive language reviewed (`check-inclusive-language.py` passes)
- [ ] Accessibility checklist completed
- [ ] No offensive content identified
- [ ] No stereotypes identified
- [ ] Ethical-use statements present
- [ ] Copyright and privacy reviewed
- [ ] Screenshots and visuals reviewed

## 6. Learner experience

- [ ] Onboarding checklist completed (`BEGINNER-HELP-COVERAGE.md`)
- [ ] "What do I do next?" obvious after login
- [ ] Learner understands what a flag is
- [ ] Success criteria visible
- [ ] Learner knows what to do after exercise one
- [ ] Help or hint system available
- [ ] Learner can send a help request without stopping the lab, and is told a
      person has been notified
- [ ] Asking for help is explicitly not graded (stated in the manual and the
      onboarding email)

## 7. Survey collection

- [ ] Consent statement shown (onboarding template)
- [ ] 10-question survey completed
- [ ] Completion times collected
- [ ] Assistance requests tracked
- [ ] Open feedback reviewed

Targets: average ≥4/5; ≥85% would return; ≥80% would recommend; **≥90%
discovered something they want to learn more about**.

## 8. Defects

Critical (fix before expanding): registration, login, inaccessible content,
broken flag submission, lab launch.
High (fix before Release 7): workbook gaps, missing instructions, navigation.

## 9. Exit deliverables

- [ ] Pilot summary report
- [ ] Survey results analysed
- [ ] Top learner pain points identified
- [ ] Defect backlog prioritised
- [ ] Release readiness assessment
- [ ] Release 7 recommendations

## 10. Decision

- **GO:** ≥80% complete, ≥80% within 15 minutes, no critical defects,
  accessibility and content reviews passed, satisfaction targets met.
- **CONDITIONAL GO:** minor onboarding issues, no critical platform concerns.
- **NO GO:** completion below target, significant confusion, critical defects.

## Sign-off

| Role | Name | Approved |
|---|---|---|
| Pilot lead | | ☐ |
| Content reviewer | | ☐ |
| Technical reviewer | | ☐ |
| Accessibility reviewer | | ☐ |
| Security reviewer | | ☐ |
| Learner advocate | | ☐ |

Outcome: ☐ GO ☐ CONDITIONAL GO ☐ NO GO

Primary recommendation: ______________________________________

Highest-priority fix before Release 7: ________________________

Date: ____________________
