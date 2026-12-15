# Forgejo on Unraid

Private Git for the OpenCyberRange work, sized for the Unraid host: about 1 GB
RAM idle, a single container, SQLite, and Authentik OIDC. Artifact Keeper stays
the registry and scanner; Forgejo is source, reviews, issues, and webhooks.

## Prerequisites

- Unraid with the SSD cache pool (appdata must not live on the parity array).
- DNS name, for example `git.swocts.com`, and a reverse proxy with TLS
  (Nginx Proxy Manager, SWAG, or Traefik) forwarding HTTPS to Unraid `:3000`.
- Ports `3000` (web, proxy only) and `2222` (SSH clone) free on the Unraid host.
- An Authentik admin token (the script can read it from
  `authentik-server-1` when run on the Authentik host).

## 1. Install

On the Unraid terminal (no Compose plugin is installed on the current host;
use `docker run` or the **Docker Compose Manager** plugin):

```bash
mkdir -p /mnt/cache/appdata/forgejo
# Copy docker-compose.yml from this directory first, then either use Compose
# Manager or translate it to a `docker run` script such as
# /mnt/cache/appdata/forgejo-stack/run.sh on the deployed host.
docker compose -f docker-compose.yml up -d
```

The deployed host keeps the stack in `/mnt/cache/appdata/forgejo-stack/run.sh`
and data in `/mnt/cache/appdata/forgejo`. The image is
`codeberg.org/forgejo/forgejo:10`; bump the tag deliberately and read the
release notes first.

Add the reverse proxy host: `git.swocts.com` → `http://<unraid-ip>:3000`, with
TLS (for example Nginx Proxy Manager). Do not expose port 3000 directly to the
internet.

## 2. First run

1. Open `https://git.swocts.com/`.
2. Complete the setup wizard. Use SQLite, disable self-registration, set the
   admin account, and set the repository root to `/data/git/repositories`.
3. Confirm SSH clone works on port 2222.
4. Clone the public key to your workstation and test over SSH.

## 3. Authentik OIDC

Run the helper on the Authentik host (it reuses the existing authorization
flows and signing key):

```bash
python3 authentik_oidc.py --hostname git.swocts.com \
  --authentik-public-url https://<authentik-host>
rm authentik_oidc.py   # it prints the client secret; keep the output in a secret manager
```

The helper creates the `Forgejo` provider and application with callback
`https://git.swocts.com/user/oauth2/authentik/callback`, issuer
`https://<authentik-host>/application/o/forgejo/`, and the
`authorization_code`/`refresh_token` grant types. Register the source in
Forgejo with the CLI (the provider block in `app.ini` is not loaded by
Forgejo 10 when the source lives in the database):

```bash
docker exec -u git forgejo forgejo admin auth add-oauth \
  --name authentik --provider openidConnect \
  --key <client_id> --secret <client_secret> \
  --auto-discover-url https://<authentik-host>/application/o/forgejo/.well-known/openid-configuration \
  --scopes openid --scopes profile --scopes email \
  --group-claim-name groups --admin-group swocts-platform-admins
```

Enable OAuth account creation while keeping local registration off, either in
`/mnt/cache/appdata/forgejo/gitea/conf/app.ini`:

```ini
[service]
DISABLE_REGISTRATION = true

[oauth2]
ENABLED = true

[oauth2_client]
ENABLE_AUTO_REGISTRATION = true
USERNAME = nickname
```

`USERNAME` accepts `nickname`, `email`, or `userid` in Forgejo 10 (anything
else logs a warning and falls back to `nickname`). Use the
`FORGEJO__oauth2__ENABLED=true`,
`FORGEJO__oauth2_client__ENABLE_AUTO_REGISTRATION=true` and
`FORGEJO__oauth2_client__USERNAME=nickname` container environment variables,
then restart the container. `[service] ENABLE_AUTO_REGISTRATION` is
a different setting and does not control OAuth provisioning. Use **Sign in with
Authentik** on the login page; an unknown Authentik user is created in Forgejo
on first sign-in. Do not use the local sign-in box to link an Authentik account
— that form expects a local Forgejo password.

Admin elevation is assigned in Forgejo to the `swocts` account (or via the
`swocts-platform-admins` Authentik group mapping).

## 4. Backups

Install `backup.sh` as an Unraid **User Script** and schedule it daily:

```bash
cp backup.sh /boot/config/plugins/user.scripts/scripts/forgejo-backup/script
```

It writes `forgejo-<date>.zip` and `app-<date>.ini` to
`/mnt/user/backups/forgejo`, keeps 14 days, and reminds you to copy off-host.
Restore test before relying on it:

```bash
docker run --rm -it -v /mnt/user/appdata/forgejo-restore-test:/data \
  codeberg.org/forgejo/forgejo:10 forgejo restore \
  -c /data/gitea/conf/app.ini /tmp/forgejo-<date>.zip
```

Copy the `app.ini` and any LFS/attachment data as well; the dump covers the
database, repositories, attachments, and LFS objects.

## 5. CI and Artifact Keeper

- Use a separate **forgejo-runner** container for Forgejo Actions; do not mount
  the Unraid Docker socket into Forgejo. Give it a dedicated label such as
  `ak-smoke` so it only runs workflows written for this host, not mirrored
  GitHub `ubuntu-latest` jobs. Prefer rootless/Kaniko builds.
- Push built images to `<artifact-keeper-host>:19443/docker-local/<name>:<tag>`
  on Artifact Keeper and let it scan them; do not enable a second registry in
  Forgejo. The `generic-local` and `docker-local` repositories are reached by
  repository variable `AK_URL` and secret `AK_TOKEN` (a repo-scoped service
  account token). The smoke workflow is
  `.forgejo/workflows/artifact-keeper-smoke.yml`.
- Pull Python and npm dependencies through the `pypi-proxy` and `npm-proxy`
  repositories.
- Mirror `opencyberrange` from GitHub with a scheduled `git push --mirror`
  job; Forgejo's built-in pull mirroring may not be available in every build.

## 6. Harden

- Keep self-registration disabled; approve accounts through Authentik.
- Require 2FA on local accounts; most users use OIDC.
- Restrict the web UI to the reverse proxy and the LAN.
- Pin the Forgejo tag and read release notes before upgrading; take a backup
  immediately before each upgrade.
- Add a blackbox probe for `https://git.swocts.com` and alert on disk usage,
  backup failure, and container restarts.
