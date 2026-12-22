# Setup and onboarding (frontend)

## Purpose

Guide a new deployment from first boot to a usable platform: create the first
administrator, choose security settings, enable modules, and review the choices.
Also host the privacy and usage pages that explain what the platform collects.

## Routes and views

| Route | View | Notes |
|---|---|---|
| `/setup` | `Setup.vue` | four-step wizard: account, security, modules, review |
| `/privacy` | `Privacy.vue` | full privacy notice |
| `/privacy/youth` | `YouthPrivacy.vue` | under-18 safeguards summary |
| `/usage` | `components/UsageDashboard.vue` | public usage page; authenticated users may also open it |
| `/about` | `PublicAbout.vue` | public about page |
| `/about/installation` | `About.vue` | authenticated installation and build inventory |
| `/badges/:jti` | `BadgeViewer.vue` | public Open Badge 3.0 viewer |

## API calls

| Action | Endpoint |
|---|---|
| Setup status | `GET /api/setup/status` |
| Create first admin | `POST /api/setup/complete` |
| Public config | `GET /api/config/public` |
| Privacy settings | `GET/PUT /api/auth/settings` |
| Consent | `/api/consent/*` |
| About inventory | `GET /api/about` |
| Usage | `GET /api/usage/*` |

## Behaviour that matters

- **Setup token.** If `SETUP_TOKEN` is set, the wizard requires it. This prevents
  a stranger claiming the first admin between boot and setup.
- **One-time setup.** Once an admin exists, `/setup` is closed.
- **No default credentials.** There is no built-in admin password.
- **Privacy defaults.** New accounts start private: no public scoreboard, no
  public certificates, no optional email. The administrator privacy-mode default
  is configurable in Platform settings.
- **Modules.** Optional modules are mounted by the backend registry; the wizard
  only enables what the edition supports.
- **Public pages.** `/usage`, `/privacy`, `/privacy/youth`, `/about`, `/verify`,
  and `/badges/:jti` are reachable without an account where the build allows it.

## Storage

Setup state is held in the backend. The browser does not persist a setup token
after completion. Remove `SETUP_TOKEN` from `platform/.env` and restart the
backend after setup.

## Run and test

```bash
cd platform/frontend
npm run dev
npm test
```

Backend coverage: `tests/test_setup_gate.py`, `tests/test_public_config_api.py`,
`tests/test_privacy.py`, `tests/test_feature_flags.py`.

## Extension checklist

- Add the step and the validation.
- Do not make setup repeatable after the first admin exists.
- Do not ship a default password.
- Add a test for an unauthenticated setup attempt and a second setup attempt.
- Update the privacy notice if the step collects a new field.
- Remove the setup token from the environment after completion.

## Related

- [Local development](../../../local-development.md)
- [Backend roles and admin](../../../backend/features/roles-and-admin/README.md)
- [Privacy notice](../../../../docs/PRIVACY-NOTICE.md)
- [Minor-safe defaults](../../../../docs/MINOR-SAFE-DEFAULTS.md)
