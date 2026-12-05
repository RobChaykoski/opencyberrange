# Contributing to OpenCyberRange

Thank you for your interest in contributing to OpenCyberRange.

This repository is an updated build maintained by Robert Chaykoski, based on the
original OpenCyberRange/OCR-Lite build by Lewis Heuermann. Contributions must
preserve the upstream copyright, `Required Notice:`, and license terms. The
updated build was created with AI assistance and reviewed by a human maintainer;
see [`BUILD_NOTICE.md`](BUILD_NOTICE.md) for provenance and
[`LICENSING.md`](LICENSING.md) for the license summary.

## Contributor License Agreement

External **code** contributions require a signed Contributor License Agreement
(CLA) before they are merged. The CLA lets the maintainer use, modify,
distribute, and sublicense your contribution, including in the commercial
Enterprise edition, while you keep copyright in your work. It does not change
the public licence for the Lite edition.

The current agreement is [`.github/CLA.md`](.github/CLA.md). To sign it, open an
issue titled `CLA: <your name>` or contact the maintainer. Do not open a code
pull request until the signed CLA is on file; a pull request without one can
still be reviewed, but it cannot be merged into the commercial tier.

## How to Contribute

### Before you start

- Python 3.13, Node 22, PostgreSQL 15, Valkey 9.1.3, and Docker Compose v2.
  Current pins are in [`versions.yaml`](versions.yaml).
- Backend tests: `cd platform/backend && pytest -q` with `TEST_DATABASE_URL`
  pointing at a throwaway PostgreSQL database.
- Frontend: `cd platform/frontend && npm ci && npm run lint && npm run build`.
- Security checks: `pip-audit -r platform/backend/requirements.txt` and
  `npm audit --omit=dev` in `platform/frontend` should stay clean.
- Security design: read the [OWASP Top 10 baseline](docs/V2-SECURITY-OWASP-TOP-10.md)
  before changing an interface, data model, authentication path, or integration.
  List the categories the change touches in the pull request.
- Security delta review: run `python scripts/security-delta-review.py` before
  every commit. It applies the project software-security skill to the changed
  files and prints the manual permissions, inputs, database, output, secret, and
  dependency checklist. CI runs the same script on every pull request. To run it
  automatically on commit:

  ```bash
  git config core.hooksPath .githooks
  ```

  The hook only fails on high-confidence findings. Warnings still need a human
  decision.

### Documentation and screenshots

Follow the
[documentation skill](.opencode/skills/documentation/SKILL.md). Before opening
a pull request that changes a version, count, route, setting, or screenshot,
run:

```bash
python scripts/documentation_map.py --check
python scripts/check-links.py Manual-Lite docs Workbook --mkdocs
python scripts/check-doc-assets.py
python scripts/generate-api-manual.py --check
python scripts/generate-lab-outcomes.py --check
python scripts/generate-lab-manifests.py --check
python -m mkdocs build -f mkdocs-manual-lite.yml --strict
```

The build must be warning-free. Screenshots must use synthetic demo data on the
development host, must show the current release, and must be reviewed for
personal data before commit. See
[Refreshing the manual screenshots](docs/MANUAL-SCREENSHOTS.md). Desktop
behaviour that is a deliberate trade-off belongs in
[`RangeBox/SECURITY-MODEL.md`](RangeBox/SECURITY-MODEL.md), not only in a code
comment.

### Reporting Bugs

Open an issue on GitHub with:
- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Docker version, etc.)

### Feature Requests

Open an issue with the `enhancement` label describing:
- What you'd like to see
- Why it would be useful
- Any implementation ideas

### Code Contributions

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Run validation: `python3 scripts/validate-lab.py labs/{Track}/{slug}/`
5. Commit with clear messages
6. Open a pull request against `main`

### Exercise Contributions

New exercise scenarios are especially welcome. Each exercise is a self-contained directory with a `lab.yaml`, a `docker-compose.yml`, and its container build files.

To contribute an exercise:
1. Scaffold it with the generator: `python3 scripts/new-lab.py --track web --level 4 --name "Reflected XSS"`. Run it with `--list` first to see which levels are seeded and which are still empty.
2. Fill in `lab.yaml` and replace the placeholder target in `containers/target/`.
3. Build and test locally with `docker compose up`.
4. Validate with `python3 scripts/validate-lab.py platform/labs/{Track}/{slug}/` (the generator runs this for you).
5. Submit a pull request or upload the ZIP via the Instructor Panel.

Available track slugs include `windows`, `linux`, `web`, `network`, `malware`,
`ot`, `ai`, `osint`, `beginning-cybersecurity`, and `software-security`. AI labs use
`category: ai` and must follow the safety rules in the AI Hacking workbook:
deterministic mock targets, no real model keys, no external network dependency
for the core solve path, and no real personal data, credentials, or malware.

New labs are written as `visibility: draft`, so they stay out of the student curriculum and out of the prerequisite chain until you are ready to publish them. The generator also refuses to reuse a lab number within a level, so new exercises sort after the existing ones instead of tying with them. Run **Admin -> Scan for Exercises** (or `python /app/app/scripts/discover_labs.py` in the backend container) to load the lab after adding it.

### Design and frontend changes

For UI work, load the project skill at
`.opencode/skills/opencyberrange-design/SKILL.md` first. It is the project source
of truth for tokens, page patterns, accessibility, Vue conventions, and course
content. The generic `ui-ux-pro-max` skill is available as an advisory input, but
the project skill takes precedence.

For course, lab, workbook, persona, or achievement content, also load
`.opencode/skills/opencyberrange-inclusive-curriculum/SKILL.md`. It covers
inclusive representation, avoiding stock hacker/victim tropes, and adding a
restrained near-future AI texture without turning the exercise into science
fiction.

For learning-outcome reporting, load
`.opencode/skills/opencyberrange-learning-impact/SKILL.md`. It defines the
metric families (retention and recall, working-memory load, rapid decision
quality, reprioritisation, transfer and calibration), the learner/instructor/
organisation report templates, and the event schema for future timing and
coordinated-support features. Treat every measure as a proxy, never a diagnosis
or a public ranking.

Before submitting frontend changes:

```bash
cd platform/frontend
npm run lint
npm run build
```

### AI-assisted contributions

AI assistance is allowed, but the human contributor remains responsible for the
result. In the pull request:

- State that the change was AI-assisted.
- List the tests, builds, or manual checks you ran.
- Verify commands, claims, and licence implications rather than trusting
  generated text.
- Do not submit generated secrets, personal data, or unlicensed third-party
  content.

### Documentation and workbooks

Workbook source lives in `Workbook/`. The built wiki is generated with MkDocs
and checked into `platform/frontend/wiki/`.

- Add or update the chapter markdown in `Workbook/`.
- Add the chapter to the relevant `mkdocs-*.yml` navigation.
- Add the generated wiki output under `platform/frontend/wiki/range/<track>/`.
- Update `Workbook/index.md` when a new chapter is added.
- Keep `README.md`, `Manual-Lite/`, and workbook links consistent with the
  current track and lab names.

### Documentation

Improvements to documentation, installation guides, and tutorials are always appreciated.

## Code of Conduct

All participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md). It
covers learners, instructors, administrators, contributors, and event
participants, and it includes the lab-safety rules, privacy expectations,
minor-safety rules, reporting contacts, enforcement steps, and appeal path.

Report a conduct concern to `conduct@swocts.com`, a security concern to
`security@swocts.com`, or a privacy concern to `privacy@swocts.com`. Do not use
a public issue for a personal or security report.

## License

By contributing, you agree that your contributions will be licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE), the same license as this project.
