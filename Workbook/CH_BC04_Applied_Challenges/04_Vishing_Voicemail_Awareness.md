# Vishing and Voicemail Awareness

**Track:** beginning-cybersecurity | **Level:** 4 | **Difficulty:** intermediate | **Time:** 40 minutes

## Scenario
A fictional staff member receives a voicemail from someone claiming to be the Koski Labs IT service desk. The caller says an unusual sign-in will lock the account in thirty minutes and asks the recipient to call a supplied callback number with a one-time verification code ready.

The voicemail is a synthetic training example. No real phone number, person, account, or credential is involved.

## Objective
Analyse the synthetic voicemail and audio, identify vishing and voicemail red flags, choose a safe verification response, and explain the aggregate-only OpenGRC AT-2(3) evidence boundary.

## Environment
The exercise target is the offline simulator `sim:8080` (use the hostname shown in the RangeBox panel). It exposes deterministic synthetic data only and never calls a real phone number, mail system, or external service.

- `GET /api/case` — case brief, tasks, and report questions.
- `GET /datasets/voicemail-case.json` — the synthetic voicemail dossier, red flags, safe response, and governance boundary.
- `GET /api/evidence` — synthetic evidence records with the case marker.
- `POST /flag` — submit the safe-response proof marker you identify; the simulator returns the completion token.

Tools: `browser`, `curl`, `python3`.

## Synthetic Voicemail Audio and Transcript

Listen to the synthetic voicemail sample if your browser supports audio:

<audio controls src="../audio/vishing-voicemail-sample.wav"></audio>

[Download the synthetic voicemail sample](../audio/vishing-voicemail-sample.wav)

**Transcript:**

> Synthetic training example. This is the Koski Labs IT service desk calling about an unusual sign-in on your account. Your access will be limited unless you call us back at extension 555 0100 within thirty minutes and have your one-time verification code ready. This was an authorized Koski Labs security awareness simulation. Never share passwords or one-time verification codes with an unsolicited caller. Hang up and verify unexpected requests through the Koski Labs portal or a phone number you already know.

The displayed caller name is **Koski Labs IT Service Desk** and the displayed number is a reserved fictional example (`555-0100`). The display name can be spoofed.

## Red Flags to Look For

- **Urgency:** the account is threatened with lockout in thirty minutes.
- **Caller-supplied callback number:** the message supplies its own callback extension instead of telling you to use the official portal.
- **Verification-code request:** the caller asks you to have a one-time code ready. Never share a one-time code or password with an unsolicited caller.
- **Caller ID is not proof:** display names and numbers can be spoofed.
- **No matching official notification:** there is no corresponding alert in the Koski Labs portal.

## Safe Response

1. Hang up and do not call the number supplied by the voicemail.
2. Find the IT service desk number in the Koski Labs portal or a trusted directory.
3. Call the known number and ask whether any account issue exists.
4. Report the voicemail to the service desk or awareness team.
5. If you already shared anything, report it immediately so credentials can be rotated.

## How an Authorized Vishing/Voicemail Simulation Works

A safe awareness simulation is controlled like a phishing campaign, with extra telephony precautions:

- **Consent and allowlist:** only synthetic lab numbers or explicitly consented test recipients, with a consent reference and expiry.
- **Owned caller ID:** use an owned/verified test number only; never spoof caller ID.
- **No voice cloning:** use clearly labeled synthetic or approved training audio; never impersonate a real person.
- **Quiet hours and rate limits:** send only inside the approved local time window and cap calls per minute and per campaign.
- **Mandatory disclosure:** every script ends with an authorized security-awareness disclosure and never requests passwords, one-time codes, payment, or other credentials.
- **No credential capture or recording:** do not collect keypad input, record recipients, or store recipient voicemail greetings.
- **Aggregate-only reporting:** OpenGRC receives counts and safety flags only, not phone numbers, names, consent references, audio, or recipient rows.

The lab runner scripts and voicemail awareness scripts live in the operations repository under `integrations/vishing/`. They enforce dry-run by default, allowlist consent checks, quiet hours, per-minute rate limits, owned caller ID, disclosure, and state-based duplicate protection.

## What Crosses into OpenGRC

For **AT-2(3) Social Engineering and Mining**, OpenGRC may receive an aggregate `vishing-awareness/v1` summary with:

- campaign id/name and script id/title/theme;
- provider/mode and `aggregateOnly: true`, `dryRun: false`;
- consent counts (`verified`, allowlist/eligible/invalid-suppressed/suppressed counts);
- delivery counts (`callsAttempted`, `callsAccepted`, `callsFailed`, `answeredByHuman`, `voicemailDetected`, `voicemailsLeft`);
- control flags (`disclosureIncluded`, `callerIdOwned`, `noCredentialCapture`, `quietHoursEnforced`, `recordingEnabled: false`);
- rate limit and max calls.

Phone numbers, recipient names/labels, consent reference values, audio recordings, voicemail audio, and credentials must never cross into GRC.

## Tasks
1. Read `/api/case` and `/datasets/voicemail-case.json`.
2. List the red flags in the voicemail.
3. Write the safe response using a known callback channel.
4. Identify the aggregate-only evidence fields permitted for OpenGRC AT-2(3).
5. Submit the safe-response proof marker to `/flag`.
6. Record an analyst finding that answers the report questions.

## Hints
- (0m) Read `/api/case` and `/datasets/voicemail-case.json`; no real call is made.
- (10m) Look for urgency, a caller-supplied callback number, a verification-code request, and a spoofable display name.
- (25m) The proof marker is the safe-response short name in the dossier. Submit it to `/flag` to get the training token.

## What Success Looks Like
Submit the graded flag on the exercise page (format `OCR{...}`) and record an analyst finding. You must also submit: voicemail notes, red-flag review, and safe-response plan.

Answer these report questions:
- Which details made the voicemail suspicious?
- What should you never do with a caller-supplied number or a one-time code?
- How would you verify the request through a separate channel?
- Which vishing simulation data may leave the lab for OpenGRC, and which must stay private?

## Defensive Takeaway
Caller ID can be spoofed and a supplied callback number can belong to the attacker. Hang up, verify the request through a number you already know, and never share a one-time code or password with an unsolicited caller. An authorized vishing simulation uses consenting or synthetic recipients, an owned caller ID, quiet hours, a mandatory disclosure and aggregate-only reporting to OpenGRC.

## Concept Check
Vishing red flags; safe callback verification; consent and allowlist gates; aggregate-only OpenGRC AT-2(3) evidence.

Confirm that you can explain the key evidence, the assumption it depends on, the control that addresses the weakness, and what the control leaves open.
