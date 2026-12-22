# External credentials and learning opportunities

## Purpose

Let a learner record courses, certifications, programs, or training completed
outside the platform and map them to Career Atlas families and Career GPS
competencies as **self-reported supporting signals**. Also serve a curated,
link-only catalogue of further-learning opportunities. These records are never
verified platform evidence and never feed hiring decisions.

## Code map

| Concern | Location |
|---|---|
| Router | `platform/backend/app/routers/learning_opportunities.py` (mounted under `/api/profile`) |
| Curated catalogue | `platform/backend/app/data/learning-opportunities.yaml` |
| Service | `platform/backend/app/services/learning_opportunities.py` |
| Career Atlas integration | `platform/backend/app/services/career_explorer.py` (`EXTERNAL_CREDENTIAL_POINTS = 15`, `EXTERNAL_CREDENTIAL_MAX = 30`) |
| Career GPS integration | `platform/backend/app/services/navigation.py` (`EXTERNAL_CREDIT = 35.0`, below `HELD_THRESHOLD = 45.0`) |
| Model / migration | `external_credentials` table, migration `0082_external_credentials` |
| Frontend panel | `platform/frontend/src/components/ExternalCredentialsPanel.vue` |

## API surface

| Method | Path | Notes |
|---|---|---|
| GET | `/api/profile/learning-opportunities` | curated opportunities grouped by subject and starter-lab ideas |
| GET | `/api/profile/external-credentials` | signed-in learner's own records and credential types |
| POST | `/api/profile/external-credentials` | create a self-reported record |
| PUT | `/api/profile/external-credentials/{credential_id}` | update an owned record |
| DELETE | `/api/profile/external-credentials/{credential_id}` | delete an owned record; returns bodyless `204` |

## Behaviour that matters

- **Ownership.** Every read/write filters by the signed-in user; another learner's
  record is not readable or editable.
- **Validation.** Title, issuer, type, subject/opportunity mapping, URL (`http`/
  `https` only), credential ID, and earned date are validated. Only catalogue
  ids may be selected as opportunities.
- **Bounded signal.** Career Atlas adds at most 15 points per mapped credential
  (30 per family); Career GPS raises mapped competency overlap to at most 35/100.
  Platform evidence counts, confidence, and held states are untouched.
- **Consent separation.** External credentials are profile data, not a derived
  Cyber DNA/GPS consent domain; they are returned with the profile summary and
  included in account export/erasure.
- **Curated links only.** Provider content is linked, not copied. The catalogue
  validator checks every subject, track, competency, and family id.
- **No provider accounts.** The platform never asks for provider credentials or
  sends learner rows to providers.

## Persistent state

| Store | Data |
|---|---|
| `external_credentials` | user, opportunity, subject, title, issuer, type, earned date, URL, credential ID, timestamps |
| `activity_events` / export | learner record and export coverage |

## Fixtures and tests

- Focused tests:

```bash
cd platform/backend
python -m pytest tests/test_learning_opportunities.py tests/test_career_readiness.py \
  tests/test_navigation.py -q
```

## Extension checklist

- Keep the YAML link-only and validate referenced ids.
- Add a migration, RLS/tenant test, export/erasure coverage, and ownership test.
- Never treat a self-reported credential as verified evidence or a hiring signal.
- Update the learner manual page
  `Manual-Lite/02_Student_Guide/35_External_Credentials.md`.

## Related

- [Career Atlas and momentum](../../../../docs/CAREER-ATLAS-AND-MOMENTUM.md)
- [Navigation contract](../../../../docs/NAVIGATION-CONTRACT.md)
- [Cyber DNA](../cyber-dna/README.md)
- [Privacy and consent](../privacy-and-consent/README.md)
- [Student Lab Workspace MVP](../../../../docs/STUDENT-LAB-WORKSPACE-MVP.md)
