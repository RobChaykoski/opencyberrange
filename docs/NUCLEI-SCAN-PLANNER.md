# Nuclei scan planner

The platform exposes ProjectDiscovery Nuclei in the tool catalogue as a
**template-scoped scan planner**, not an embedded scanner. The planner writes an
authorised command, a bounded report path, and a triage checklist. It never
sends a request, downloads templates, or runs Nuclei.

## Where it lives

- **Tools → Nuclei scan** in the sidebar, or **Tools → All tools → Open in panel**.
- **Nuclei** in the active-lab toolbar.
- Direct route served from the frontend image: `/tools/nuclei-scan/`.

The panel is same-origin static HTML, so it works on an isolated range and needs
no CSP change. The **Download Nuclei** and **Template library** links open
external documentation in a new tab.

## What the planner generates

The planner requires one HTTP or HTTPS target, one template scope, conservative
rate limits, and JSONL output. It always adds `-no-interactsh` and
`-disable-update-check` so the planned run does not use OAST callbacks or check
for updates, and it omits raw request/response pairs by default.

| Choice | What it does |
|---|---|
| Target URL | Written as one shell-quoted `-u` value; credentials and characters needing more than single-quote escaping are rejected |
| Template scope | Defaults to `http/misconfiguration/http-missing-security-headers.yaml`; custom paths or IDs are validated to a safe character set |
| Runner | `docker run --rm -v "$PWD:/work:rw" -w /work projectdiscovery/nuclei:latest` or local `nuclei` |
| Report severity | Optional `-severity` filter (`low`, `medium`, `high`, `critical`) |
| Limits | `-rl` requests per second, `-c` template concurrency, and `-timeout` seconds |
| Report | `-jsonl` and `-o nuclei-report.jsonl`; optional `-omit-raw` |

The copy button stays disabled until the learner confirms:

1. written authorisation for the target, template scope, and time window;
2. a disposable target with a restore path;
3. minimal scope: one practice app, no production host, no third-party service.

The planner does not add `-dast`, fuzzing, headless browser, interactsh, or
credentialed authentication flags. Use a reviewed custom template when a lab
needs a different check.

## Safety and privacy

- **No scan from the page.** It is a command builder and checklist.
- **No network egress.** The page does not resolve, probe, or fetch the target
  or template library.
- **No credentials in the URL.** The URL validator rejects `user:password@` and
  off-scheme values.
- **No learner data.** A target, template, or report is never sent to the
  platform. The planner has no API call and no storage beyond the local theme
  preference.
- **Templates are code.** Review a template before running it, pin or snapshot
  the template set for a class, and do not use templates that call back to
  third-party services or request credentials. Reports may contain headers,
  paths, or response snippets; keep them inside the lab.
- **Authorised targets only.** Point the command at a lab app or an isolated
  disposable target. Do not scan shared services, the platform host, or the
  internet.

## Reading the report

1. Open `nuclei-report.jsonl` and sort findings by severity and template ID.
2. Read the matched template and extracted evidence, not only the finding name.
3. Reproduce each candidate finding by hand. Nuclei templates report candidates;
   a person confirms an issue.
4. Mark false positives. Missing headers, CDN defaults, and custom login flows
   create noise.
5. Write the impact in the app's own terms: what data, whose account, what
   action.
6. Record the fix, the retest, and the residual risk in the workbook or
   DefectDojo.

Nuclei cannot tell you whether a business rule is wrong, whether one user can
reach another user's data, whether a finding is exploitable in this
deployment's network and identity context, or whether the app is safe. A clean
template scan is not a security proof.

## Attribution

Nuclei is an MIT-licensed project by ProjectDiscovery, Inc. The planner is
first-party static HTML; it does not bundle, download, or redistribute Nuclei or
its templates. If a future lab image installs Nuclei or a template bundle, add
the licence text, SBOM entry, template provenance, and image pin to the release
records.

## Acceptance checks

- A valid `http://` or `https://` target and template produce a command; invalid
  targets and templates do not.
- Docker and local modes produce the expected prefixes.
- `-no-interactsh`, `-disable-update-check`, `-jsonl`, and the configured limits
  are always present; `-omit-raw` follows the checkbox.
- The copy button is disabled until all three authorisation boxes are ticked.
- The page makes no network request when fields change.
- Keyboard and screen-reader use: labelled fields, a visible focus ring, and a
  status announcement after copying.
