# Chapter Review — Stage 3: Defensive Evidence

## What You Practised

- Reading a web server access log
- Comparing successful and failed requests
- Spotting repeated probing from one source address
- Checking file integrity and provenance before trusting an artifact
- Explaining evidence without guessing beyond it

## Check Your Understanding

**1.** What does a `404` status code mean in an access log?

**2.** Why can repeated `404` requests from one address be suspicious? What else
could explain them?

**3.** What is the difference between finding a suspicious line and proving what
an attacker did?

**4.** A line returns `200 OK`. Name two things that still might not have
happened.

**5.** Why should a defender avoid publishing a log that contains real IP
addresses, usernames, or personal information?

## Media Provenance

**6.** A photograph carries camera metadata and its hash matches the value in a
supplied provenance record. Does that prove the photograph is authentic?
Explain what the matching hash does and does not establish.

**7.** Why is a provenance record supplied by the same source as the image not
independent corroboration?

**8.** Name one detail in an image or its metadata that can support a conclusion
and one that can be edited or forged.

## What Would You Do Next?

A web server records several failed requests followed by a successful response
from the same source. No authentication records or application logs are
available.

1. What can you confirm from the web log alone?
2. What remains unknown?
3. What additional evidence would help?
4. Would you escalate, and what would you include in the report?

Escalation has levels: no immediate action, more investigation, escalation to the
service owner or security team, or immediate containment. Say which level this
evidence supports and why it does not yet support a higher one.

## Practical Check

Do this on your own before checking the answers. Use the evidence you collected
in Exercises 3.1 and 3.2.

| Task | What you should be able to show |
|---|---|
| Collect and validate | The source URL, the downloaded file, and its SHA-256 hash |
| Identify | The log entries that stand out and the field that makes them stand out |
| Explain | Observation, interpretation, confidence, and one alternative explanation |
| Provenance | A comparison of the two images' sources, metadata, and corroboration |
| Limits | One claim the evidence does not support |
| Recommend | A concrete next step, and whether it is investigation or escalation |

## Command Cheat Sheet

These assume the exercise's log format: the status code sits between spaces.

| Command | What it does |
|---|---|
| `curl --fail --show-error --silent http://logs.lab:8080/access.log -o access.log` | Download the log; fail instead of saving an HTTP error page |
| `head -n 3 access.log` | Check the file looks like the expected log |
| `sha256sum access.log` | Record the file's integrity |
| `grep " 200 " access.log` | Show successful responses |
| `grep " 404 " access.log` | Show requests the server could not find |
| `grep "<address>" access.log` | Show activity from one source |

`grep " 200 "` matches a status code in a fixed field. It is not a general log
parser: a `200` in a path or a user agent would match too. `awk '$9 == 200'`
selects the field directly when the format is known.

## Key Takeaways

- Logs are evidence, not conclusions.
- `200` means the server answered successfully; it does not prove authentication,
  authorisation, or that anything sensitive happened.
- A pattern of failures followed by a successful response is worth investigating,
  not proof of an attack.
- A matching hash shows the file is the one referenced. It does not show the
  record is trustworthy or that the content is genuine.
- Corroboration must come from genuinely separate sources.
- Defensive security includes protecting the evidence itself and the people it
  describes.

## Where Next?

Stage 4 applies these investigation habits to a browser-only community event
challenge. You will inspect a fictional conference portal, check where a file came
from, and protect the people whose information appears in it.

## Free practice and certification next steps

These optional free resources match this chapter. They do not replace the
lab or this workbook.

- **Cisco NetAcad** — free networking and cybersecurity foundations: <https://www.netacad.com/>
- **TryHackMe** — beginner-friendly guided rooms: <https://tryhackme.com/>
- **CyLab Security Academy** — free CTF-style cybersecurity learning: <https://learn.cylabacademy.org/>
- **ISC2 Certified in Cybersecurity** — free entry-level training and exam pathway: <https://www.isc2.org/landing/1mcc>

See [Free training and certifications](../FREE-TRAINING-AND-CERTIFICATIONS.md)
for the full map and the privacy note.
