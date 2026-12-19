# Chapter Review

## What You Practised

- Mapping a public web surface before touching its links
- Using `robots.txt` as a discovery hint
- Reading HTML and JavaScript source instead of only rendered pages
- Inspecting image metadata and extracting an LSB payload
- Reading EXIF, GPS, device, and author metadata from a published image
- Running a self-audit across search results, a breach record, metadata, and stale profiles
- Writing a finding with an action, an owner, and a verification step
- Searching public code for leaked staging material
- Reading a live public homepage's metadata and head section

## The OSINT Loop

1. **Scope** — what are you allowed to look at?
2. **Collect** — save the page, file, or response exactly as served.
3. **Verify** — corroborate the finding with a second source.
4. **Record** — note the URL, timestamp, command, and result.
5. **Report** — explain impact without publishing real secrets.

## Capstone Questions

1. Correlate the badge ID `KR-0421` across the profile, the badge image, the
   SWOCTS homepage, and the public repository. What does the combination
   reveal that no single source does?
2. Which finding would be most useful to an attacker, and why?
3. Which finding is the easiest for the defender to fix?
4. What would you remove from Trailline Connect before making it public?
5. How would you prove the public-repository flag is real without copying
   the secret into your report?
6. An image passes a visual review but still leaks its location. Which metadata
   fields would you check, and where would you add the stripping step?
7. In the researcher self-audit, which exposure would you remove first, and what
   verification would prove it stayed removed?

## Responsible Disclosure

If this were a real assessment:

- stop collecting once you have enough to prove the issue
- do not download unrelated personal data
- report privately to the owner
- give them a reasonable window to fix it
- never publish a live token, credential, or personal record

## Further Practice

- Search a public repository for `TODO` comments near authentication code.
- Compare a PNG before and after a metadata strip with `exiftool -all=`.
- Use `zsteg` on a harmless test image that you created yourself.
- Read the [University of Toronto OSINT self-audit for researchers](https://security.utoronto.ca/best-practices-tips/open-source-intelligence-osint-self-audit-for-researchers/)
  as a second checklist. It is reference material, not lab content; do not
  apply it to another person.
- Read the source of a small open-source web app and list every asset it
  loads. Ask which of those assets could leak information.

## Free practice and certification next steps

These optional free resources match this chapter. They do not replace the
lab or this workbook.

- **TryHackMe** — guided OSINT and reconnaissance rooms: <https://tryhackme.com/>
- **KC7 Cyber** — free investigation cases: <https://kc7cyber.com/>
- **IBM SkillsBuild** — free courses and job-role learning paths: <https://skillsbuild.org/learning-catalog>

See [Free training and certifications](../FREE-TRAINING-AND-CERTIFICATIONS.md)
for the full map and the privacy note.
