# GoPhish Phishing Simulation Operations

**Track:** beginning-cybersecurity | **Level:** 4 | **Difficulty:** intermediate | **Time:** 45 minutes

## Scenario
A fictional awareness team is preparing a simulated phishing campaign in GoPhish. The draft dossier uses realistic themes — an MFA reset notice, a policy acknowledgement reminder, a shared risk brief, a vendor payment change, and a mailbox quota warning. One campaign is shown in detail. It contains unsafe or missing choices that would turn an awareness exercise into a privacy and compliance problem.

## Objective
Review the draft campaign against a safe-boundary checklist, correct the unsafe settings, and explain how aggregate GoPhish summaries can become OpenGRC AT-2 evidence without exposing recipients.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never contacts the internet, a real GoPhish instance, or a mail server.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /datasets/gophish-campaign.json` — the synthetic draft campaign dossier and safe-boundary checklist.
- `GET /api/evidence` — the synthetic evidence dossier with a case marker.
- `POST /flag` — submit the safe-boundary proof marker you identify; the simulator returns the completion token for validation.

Tools: `curl`, `python3`.

## How GoPhish fits together

| Object | Purpose | Safety question |
|---|---|---|
| Template | Email subject, plain text, and HTML, with personalization variables such as `{{.FirstName}}` and `{{.URL}}` | Is the content approved, fictional, and free of real sensitive data? |
| Landing page | Page displayed after a click; may be education-only or a simulation form | Are `capture_credentials` and `capture_passwords` disabled? |
| Group | Recipients and optional personalization fields | Is the list synthetic or consented, with a verified allowlist? |
| SMTP profile | Mail relay used for sending | Is it an approved local sink for dry runs, not an unverified relay? |
| Campaign | Combines template, page, group, SMTP profile, URL, and sending window | Was the scope approved and scheduled before launch? |
| Results and timeline | Per-recipient events stored inside GoPhish | Do raw rows stay inside GoPhish and out of GRC? |

A safe awareness workflow is: define fictional scenarios and education-only pages, import only synthetic or consented recipients, test against a local sink, approve the scope, launch within an agreed window, and review aggregate metrics. GoPhish API clients authenticate with the raw key in the `Authorization` header; read-only collectors use `GET /api/campaigns/` and `GET /api/campaigns/{id}/summary`.

## What crosses into OpenGRC

When GoPhish campaign summaries are collected as `awareness-training` evidence for **AT-2 Literacy Training and Awareness**, OpenGRC receives aggregate values only:

- campaign id and name, status, template and landing-page names;
- aggregate `stats` (total, sent, opened, clicked, submittedData, emailReported, error);
- aggregate `rates` (openedPct, clickedPct, submittedPct, reportedPct);
- period dates and `campaignAgeDays`, plus `aggregateOnly: true`.

Recipient email addresses, names, positions, IP addresses, user agents, timeline rows, and submitted data stay inside GoPhish. A click rate is a measurement, not a verdict on a learner: an organization sets its own acceptable awareness threshold and follows up with education and reporting.

## Tasks
1. Inspect `/api/case` and `/datasets/gophish-campaign.json`.
2. Compare `draft_settings` with `safe_boundary`. List each unsafe or missing choice and its safe replacement.
3. Explain which aggregate fields may leave GoPhish for OpenGRC AT-2 and which recipient-level data must stay inside GoPhish.
4. Submit the safe-boundary proof marker to `/flag`.
5. Record an analyst finding that answers the report questions and explains the privacy boundary.

## Hints
- (0m) Read `/api/case` and `/datasets/gophish-campaign.json`. Focus on `draft_settings` and `safe_boundary`; no email is sent.
- (10m) Compare recipient scope and consent, credential capture, submitted-data storage, SMTP profile, and the fields allowed to cross into OpenGRC.
- (25m) The proof marker is the safe-boundary short name in the dossier. Submit it to `/flag` to get the training token.

## What success looks like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: campaign config, risk review, evidence mapping.

Answer these report questions:
- Which draft settings must change before launch, and why?
- Which fields may leave GoPhish for OpenGRC, and which must remain inside GoPhish?
- How do you confirm recipients consented and belong to a synthetic allowlist?
- What does an aggregate click or report rate prove, and what does it not prove?

## Defensive takeaway
A phishing simulation is a controlled awareness exercise: approved scope, fictional or consented recipients, education-only landing pages with credential capture disabled, and aggregate reporting. GoPhish campaign summaries can support OpenGRC AT-2 evidence; recipient rows, email addresses, IP addresses and submitted data must stay out of GRC.

## Concept check
Safe simulation boundary; GoPhish object model; aggregate-only OpenGRC evidence.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
