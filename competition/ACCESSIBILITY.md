# Accessibility

Target: **WCAG 2.2 Level AA** for the learner-facing application. This is a
target and a working baseline, not a conformance certification.

## What exists

- Semantic landmarks and a skip link in the application shell.
- Keyboard operability for navigation, menus, dialogs, forms, and course
  controls; shared focus-trapped dialogs with Escape and focus restoration.
- Visible focus indicators, labelled form controls, and `role="alert"` error
  announcements.
- Status information is not carried by colour alone; light, dark, and
  high-contrast themes use shared CSS tokens.
- `prefers-reduced-motion` handling in the global stylesheet and in the new
  route-loading and RangeBox components.
- Per-learner accommodations: time multiplier (1.0x–3.0x), due-date extension,
  and a reason-required session pause.
- CI accessibility lint baseline and an accessibility test plan in
  [docs/ACCESSIBILITY.md](../docs/ACCESSIBILITY.md) and
  [docs/ACCESSIBILITY-TEST.md](../docs/ACCESSIBILITY-TEST.md).

## Known limitations

- No external accessibility audit or signed VPAT/ACR has been completed.
- The generated workbook/wiki is not covered by a full accessibility audit.
- Some legacy admin screens are keyboard-usable but were not designed against
  every WCAG 2.2 target-size and focus-not-obscured criterion.
- PDF exports have not been certified for tagging and reading order.
- Browser zoom, screen-reader, and viewport testing at 320 px, 768 px, 1440 px,
  and 200% zoom remain recommended manual release evidence.

Do not describe this build as "WCAG certified." Accessibility defects should be
reported through the project's support process with the page, browser, and
assistive technology used.
