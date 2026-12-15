# Code hosting, SSO, and registries

The project keeps its source in a self-hosted **Forgejo** (Gitea-compatible)
instance on the Unraid server, signs developers in through **Authentik**, and
stores packages and container images in **Artifact Keeper**.

## Accounts and access

| Service | URL | How you sign in |
|---|---|---|
| Forgejo (Git) | https://git.swocts.com | **Authentik** button, or a local account issued by an administrator |
| Authentik (SSO) | https://auth.swocts.com | your institution account |
| Artifact Keeper (production) | https://172.16.16.88:19443 | Authentik, or the admin credentials on the host |
| Artifact Keeper (training/dev) | https://localhost:30443 | local admin (developer workstation only) |

Forgejo self-registration is disabled. Ask an administrator to add your
Authentik account to the relevant group; the Forgejo administrator group is
`Authentik` group `swocts-platform-admins`. New Authentik users are created in
Forgejo on first sign-in. Do not share the local `swocts` administrator password
on Unraid; it lives only in `/mnt/cache/appdata/forgejo-stack/admin.txt`.

## Clone a repository

HTTPS works on the internal network and requires the certificate warning to be
accepted (see below):

```bash
git clone https://git.swocts.com/swocts/opencyberrange-next.git opencyberrange
```

SSH clone uses the Unraid host address and port `2222`; `git.swocts.com` does
not forward that port:

```bash
git clone ssh://git@172.16.16.8:2222/swocts/opencyberrange-next.git opencyberrange
```

The public GitHub repository remains a mirror for OpenCyberRange releases. The
[local development guide](local-development.md) has the full clone and setup
steps.

## Remotes and where to push

For the main `opencyberrange-next` repository:

- `origin` stays **GitHub** (`RobChaykoski/opencyberrange`). CI, signed tags,
  and the release gates run there.
- `forgejo` is the self-hosted copy at
  `https://git.swocts.com/swocts/opencyberrange-next.git`.

```bash
git remote add forgejo https://git.swocts.com/swocts/opencyberrange-next.git
git push origin main --tags
git push forgejo main --tags
```

Personal and supporting repositories (for example `opencyberrange-ha`,
`OpenGRC-Next`, `Comic-book-app`) live under the `swocts` namespace on Forgejo
and were migrated from the local workspace with all branches and tags. The
upstream `artifact-keeper-dev` checkout is not mirrored.

## Forgejo certificate

`git.swocts.com` currently uses a self-signed certificate in Nginx Proxy
Manager because Let's Encrypt HTTP-01 cannot reach the internal origin. Git
clients will fail until the certificate is trusted or verified once:

```bash
# Trust the certificate, or for a single command:
git -c http.sslVerify=false clone https://git.swocts.com/swocts/opencyberrange-next.git
```

Prefer the SSH remote while the certificate is temporary.

## Artifact Keeper

Artifact Keeper is the registry and vulnerability scanner; Forgejo does not run
a second registry.

| Repository | Use |
|---|---|
| `pypi-proxy` | PyPI pull-through cache |
| `npm-proxy` | npm pull-through cache |
| `docker-proxy` | Docker Hub pull-through cache |
| `pypi-local` | private PyPI packages |
| `generic-local` | SBOMs, checksums, generic artifacts |
| `pypi-all` | virtual repo: `pypi-local` first, then `pypi-proxy` |

Production is `https://172.16.16.88:19443` (self-signed, internal only); the
local training instance is `https://localhost:30443`. See the
[Forgejo deployment kit](../deploy/forgejo/README.md) for the server layout and
the backup script.

## Operational notes

- Forgejo runs on Unraid under `/mnt/cache/appdata/forgejo` (SSD cache pool),
  with its stack at `/mnt/cache/appdata/forgejo-stack`. It is a single
  `codeberg.org/forgejo/forgejo:10` container capped at 2 GiB.
- Nightly backups use `deploy/forgejo/backup.sh`; copy the dump and `app.ini`
  off the Unraid host and test a restore before relying on it.
- The reverse proxy is Nginx Proxy Manager on `172.16.16.11`; proxy host 64
  forwards `git.swocts.com` to `172.16.16.8:3000`.
- Never put real credentials, learner data, or production secrets in a
  repository, a commit message, or a CI variable visible to forks.
