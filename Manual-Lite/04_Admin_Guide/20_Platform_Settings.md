# Platform Settings

Platform Settings is where you tune platform-wide behavior: general identity values, security limits, lab defaults, and VPN parameters. You open it when you need to change a value that applies to every user, not to a single course or lab.

## Prerequisites

- An admin account. See [Admin Panel Overview](01_Admin_Panel_Overview.md).

## Where it lives

The settings screen is the **Platform settings** tab of the Admin Panel, reached from the **Platform settings** link in the left sidebar (or directly at `/admin?tab=settings`). Category tabs include General, Data labels, Security, Wiki, Exercises, VPN, Email, Notifications, Email templates, Features, Modules, Achievements, Question banks, Support, Identity providers, Open Badges, and LTI platforms.

The main settings tabs and the workspaces that appear alongside them.

```mermaid
flowchart LR
  S[Platform settings tab] --> G[General]
  S --> SE[Security]
  S --> L[Exercises]
  S --> V[VPN]
  S --> E[Email]
  S --> F[Features]
  S --> W[Modules / Achievements / Question banks / Support / Identity / Open Badges / LTI]
  G --> A[Platform wide values]
  SE --> A
  L --> A
  V --> A
  E --> A
  F --> A
```

## Steps

1. Open the **Platform settings** tab from the sidebar.
2. Click a category tab: **General**, **Security**, **Exercises**, **VPN**,
   **Email**, **Features**, **Modules**, **Achievements**, **Question banks**,
   **Support**, **Identity providers**, **Open Badges**, or **LTI platforms**.
   The last workspaces manage their own records rather than key/value rows.
3. Edit the values in the rows. Each row uses the control that fits its type:
   - A boolean shows an **Enabled** / **Disabled** toggle button.
   - A value whose key contains "color" shows a color picker.
   - Any other value shows a text or password input. Keys with units show the unit beside the input.
4. Hover the small **i** icon next to a setting name to read its description.
5. Click **Save changes** to write your changes.

<figure markdown>

![Admin Platform settings tab showing the category tabs and editable setting rows](img/admin-settings.png)

<figcaption>The Platform settings tab with category tabs across the top and one editable row per value.</figcaption>
</figure>

## What you should see

After you click **Save changes**, the button shows "Saving..." and then returns to "Save changes". The values you entered persist when you switch categories and return.

!!! warning "No exclamation marks in any value"
    Use `#` instead of `!` in any credential or password setting. An exclamation mark breaks shell handling through bash history expansion.

!!! warning "No Unicode dashes in any value"
    Do not paste en-dashes or em-dashes into a setting value. The PDF report generator uses a latin-1 font and crashes on Unicode dashes. Use a hyphen, comma, colon, or period.

!!! note "Secret values are masked"
    A secret value renders as a row of dots. To change it you type the full new value; the masked placeholder is not the stored secret.

## Privacy mode

The **Security** tab includes the administrator privacy controls. **Privacy Mode
(this browser)** masks usernames, emails, display names, and student IDs in the
admin views for the current browser; hover or focus a masked value to reveal it.
**Default Privacy Mode** sets whether administrators start with masking on when
they have no saved preference. An explicit per-browser choice always wins. The
sidebar keeps the same current-browser toggle for quick access.

The same tab includes **Analytics Minimum Cohort**. Course and exercise
analytics below that learner count are suppressed rather than shown as zero;
the interface distinguishes **Suppressed** from **No evidence yet**. Reports and
exports also exclude suppressed courses from aggregate totals. The default is
5 learners; set it to 0 only in a trusted test environment.

### Password breach checks

**Password Breach Check** in the Security tab is off by default. When enabled,
new passwords are checked against the Have I Been Pwned Pwned Passwords range
API using k-anonymity:

- The platform computes a SHA-1 digest locally and sends only its first five
  hexadecimal characters. The full password and full hash never leave the
  server.
- The response is matched locally by suffix; requests use `Add-Padding`.
- A listed password is rejected on registration, password change, admin user
  creation, admin password reset, and first-run setup.
- If the API is unreachable or returns an unexpected response, the check fails
  open so an offline install can still create accounts and reset passwords.
- Nothing from the breach response is stored or logged with the password.

Enable this only after confirming the deployment is allowed to make outbound
HTTPS requests to `api.pwnedpasswords.com`. Air-gapped deployments should leave
it off.

### Security events, authorization, and break-glass

The **Security** tab includes the controls behind the append-only security
event store and the centralized Authorization Service:

- **Security Event Store** writes security, audit, and privacy actions to the
  queryable event store. PostgreSQL row-level security makes the store
  append-only; there is no delete endpoint.
- **Security Event HTTP Logging** adds fallback coverage for sensitive requests
  that do not have a richer explicit event. Explicit sign-in, consent, export,
  RBAC, and break-glass events are always written.
- **Tenant Isolation** enforces `resource.institution_id == actor
  .institution_id` in the Authorization Service. Keep it on for any
  multi-institution deployment.
- **Authorization Strict Startup** refuses to start when a protected API route
  has no authentication or permission dependency. Review the startup audit
  before enabling it in production.
- **Break-glass** is off by default. When enabled, it requires a reason of at
  least 10 characters, MFA on the requester and target, an optional second
  operator approval, and a lifetime no longer than
  **Break-glass Maximum Minutes**. Every use is a `critical` security event and
  a post-use review is recorded. Break-glass never overrides a learner's
  revoked consent.
- **Portfolio Share Lifetime** is the default number of days for a learner's
  portfolio share link. Only a SHA-256 hash of the token is stored; learners can
  revoke a link at any time.

The administrator API is under `/api/admin/security`:
`events`, `events/summary`, `rbac/roles`, `rbac/permissions`,
`rbac/users/{id}`, `rbac/check`, `break-glass`, and `service-identities`. See
`docs/SECURITY-EVENTS.md` and `docs/AUTHORIZATION-SERVICE.md`.

### Security console

The **Security** tab in the Admin Panel is the operational view:

- **Events** shows summary cards and a filterable table of security, audit, and
  privacy events. Critical events include repeated authentication failures,
  export denials, and every break-glass use.
- **Break-glass** creates, approves, revokes, and reviews emergency grants.
  Enter a reason and optional incident reference. Learner id scopes the grant
  to one learner.
- **Service identities** creates a non-human credential with an explicit scope
  list. Copy the token immediately; it is shown once and only its hash is
  stored. Revoke it when the integration is retired.
- **Roles** shows the reviewed role catalog and permission counts.

The five-minute security-operations loop expires stale break-glass grants and
writes deduplicated `security.alert` events. Tune the window and threshold with
**Security Alert Window** and **Security Alert Threshold**.

### Sessions, MFA, and reauthentication

- **Session lifetime** is controlled by **Refresh Token Days** (default 30). A
  refresh token is single-use and rotates; replaying a rotated token revokes
  the session family.
- **Reauthentication Window** (default 15 minutes) controls how long a fresh
  password + MFA check remains valid for privacy, role, MFA, break-glass,
  service-identity, and export actions. The Security console and the SPA prompt
  for reauthentication when the window expires.
- **MFA lock** is separate from password lockout. Tune **MFA Max Failed
  Attempts** and **MFA Lockout Minutes**.
- **Recovery Code TTL** and **Recovery Code Count** control the single-use
  recovery-code set.
- **Password Rehash Days** controls when a successful login rehashes an old
  Argon2id hash with the current parameters.
- Lost-authenticator recovery is **Admin -> Users -> Reset MFA**. It requires the
  `mfa.reset` permission, the administrator's own password + MFA, and a written
  reason. The target's sessions and tokens are revoked.

Full details are in `docs/AUTH-LIFECYCLE.md`.

### Tenant and RLS operations

The runtime database role must be a non-superuser. PostgreSQL superusers bypass
RLS. On startup the platform backfills `institution_id` from the owning user or
course, installs derivation triggers, and enables forced RLS on the learner-data
tables. See `docs/DATABASE-MIGRATIONS.md` and `docs/RETENTION-POLICIES.md`.

### Data labels

**Data labels** settings control export classification and handling metadata.
When **Enforce data-label policy** is on, a download must pass both RBAC
(`export.data` plus the permission for the effective label) and the
institution's role, region, and label ceilings. Restricted downloads are
blocked by default; a reviewed break-glass grant is the exception. Use the
policy preview endpoint or `docs/DATA-LABELS.md` to check a decision before
enabling enforcement.

### Instructor and administrator accounts

**Maximum Privileged Accounts** controls how many instructor and administrator
accounts the install may have. The edition default is **1**. Raise it to add
more instructors or admins, or set it to **0** for unlimited. The cap applies
when you create a user or change a user's role to instructor or admin.

Use **Admin -> Users -> Create User** to add an account and choose the role.
Use **Edit** on an existing user to promote a student to instructor or admin.
The change takes effect on the account's next request.

**Timed Exercise Accommodation** adds extra time to lab sessions and session
extensions. `100%` is the normal length; `150%` gives 50% extra time; the
maximum is `300%`. Record the accommodation decision outside the platform and
use the smallest percentage that meets the learner's approved plan.

## Achievement studio

The **Achievements** tab is a grouped, filterable studio for every badge in the
platform. Built-in badges and your own goals share one catalogue, with summary
cards, a search box, and filters for group, tier, source, and state.

Each badge has a **tier** (Bronze, Silver, Gold, Platinum) and a **difficulty**
(Starter, Standard, Advanced, Expert). The point value is derived from both, so a
Platinum Expert badge is worth more than a Bronze Starter badge. Use the preview
card while you create or edit a goal to see the value before you save it.

- **Built-in** badges are code paths. They are read-only in the studio.
- **Custom** badges use a trigger and a threshold. They are evaluated after the
  built-in checks on the next correct flag.
- **Hidden** badges stay out of the learner's list until they are earned.
- Deleting a custom badge keeps awards that learners already earned.

The **Question banks** tab is separate and admin-only. It shows the full
certification-aligned question data, including answers, explanations, and public
references. Learners only ever receive a three-question sample and see the
answer key after they submit. Run **Run validation** after editing a bank; it
checks ids, correct indexes, explanations, objectives, duplicate prompts, and
references. References must be public `https://` sources, not the platform
itself.

## Advanced DNA Insights (development preview)

The **Features** tab contains **Advanced DNA Insights**
(`advanced_dna_insights_enabled`). It is **Off by default** in new installs;
verify the live setting on your deployment before asking learners to look for
the tab. When enabled, it adds these learner-facing surfaces:

- **Momentum and friction** below the Cyber DNA skill tree.
- A **Career GPS** profile tab with the Career Atlas, Career GPS 2D charts, and
  the **External learning and outside credentials** panel.
- Momentum, Career Atlas, and external-credential sections in the career-profile
  Markdown and printable HTML dossiers.

The Cyber DNA formula does not change. Momentum and the Career Atlas are a
derived reporting layer with their own version numbers. The Career Atlas links
salary bands from Canada Job Bank and the U.S. Bureau of Labor Statistics; the
figures are national planning ranges, not offers or predictions.

<figure markdown>

![Admin Settings Features tab showing the Advanced DNA Insights toggle and development-preview notes](img/admin-settings-features.png)

<figcaption>The Features tab holds the Advanced DNA Insights gate. Production keeps the default Off until the review in docs/CAREER-ATLAS-AND-MOMENTUM.md is signed off.</figcaption>
</figure>

To enable it on a development host:

1. Open **Admin -> Settings -> Features**.
2. Set **Advanced DNA Insights** to **Enabled**.
3. Click **Save Settings**.
4. Ask the learner to reload the profile. The **Career GPS** tab appears when the
   profile API returns the new data.

To disable it, set the same toggle to **Disabled** and save. The surfaces and
dossier sections disappear immediately; learner completion records are not
deleted. The setting is audited like any other platform setting.

!!! warning "Development preview only"
    Keep this setting **Off** on production until the review in
    `docs/CAREER-ATLAS-AND-MOMENTUM.md` is signed off. The feature is
    descriptive and private, but salary data and career framing need an
    institutional review before learner-facing release.

## RangeBox capacity

The **Exercises** tab includes the **RangeBox capacity** card. The platform
computes a physical maximum from the host's memory, CPU, and disk headroom. The
live cap is a percentage of the capacity ceiling, **75% by default**. The ceiling
is the measured Level 4 stress-test maximum when one has been recorded; until
then it is the computed maximum. The remaining headroom protects the backend,
database, SIEM, and interactive VNC.

The card shows the computed maximum, the measured ceiling, the saved live cap,
and the number of RangeBoxes running now. Change **RangeBox Capacity Percentage**
to any value between 10 and 100, then click **Save Settings**. The effective cap
is applied without restarting the platform.

**Run ceiling test** starts a Level 4 RangeBox VNC load test at the computed
maximum. The test spawns real desktop containers, so run it on an idle host and
follow progress in **System → Stress Tester**. A run that attempts at least 90%
of the computed maximum is recorded as the measured ceiling and the live cap is
recalculated from it. Lower the percentage if the test reports failed first-frame
latency or host pressure.

An explicit `MAX_CONCURRENT_RANGEBOXES` environment variable pins an exact cap
and bypasses the percentage. The card says so when that override is active.

## Registration email

The **Email** tab configures the SMTP relay used for registration messages and
admin test email.

1. Set **Mail Enabled** to **Enabled**.
2. Enter the **Mail Host**, **Mail Port**, and **Mail Security** values from your
   provider. Use STARTTLS on port 587, SSL/TLS on port 465, or None on port 25.
3. Enter the SMTP username and password when your relay requires authentication.
4. Set **Mail From Email** to an address your relay is allowed to send from, and
   optionally change **Mail From Name**.
5. Set **Mail Public URL** to the address students use in the browser, for
   example `https://range.example.com`. This is used in the sign-in link.
6. Click **Save Settings**, then click **Send test email**. The test goes to the
   signed-in administrator unless the API is called with another recipient.

Registration email is best effort. A missing or failed SMTP relay never blocks
account creation; the failure is logged and the account remains usable.

The same relay also sends the **Forgot username** message. A learner enters the
email address on their account and the platform mails the username to that
address only. The response is identical for unknown addresses, so the form
cannot be used to enumerate accounts. No password is ever included. Configure
SMTP before telling learners to use the **Forgot username?** link on the login
page.

!!! warning "Protect the settings database"
    The SMTP password is stored in `platform_settings` and masked in the admin
    API, not encrypted separately. Treat database backups and exports as
    sensitive, and use a relay-specific credential rather than a personal
    mailbox password.

!!! tip "Empty categories are normal"
    A category with no live settings shows "No settings in this category." That is expected, not an error.
