# Code hosting, SSO, and registries

The project keeps its source in a self-hosted **Forgejo** (Gitea-compatible)
instance on the Unraid server, signs developers in through **Authentik**, and
stores packages and container images in **Artifact Keeper**.

## Accounts and access

| Service | URL | How you sign in |
|---|---|---|
| Forgejo (Git) | https://git.swocts.com | **Authentik** button, or a local account issued by an administrator |
| Authentik (SSO) | `https://<authentik-host>` (ask an administrator) | your institution account |
| Artifact Keeper (production) | `https://<artifact-keeper-host>:19443` (ask an administrator for the host) | Authentik, or the admin credentials on the host |
| Artifact Keeper (training/dev) | https://localhost:30443 | local admin (developer workstation only) |

Forgejo self-registration is disabled. Ask an administrator to add your
Authentik account to the relevant group; the Forgejo administrator group is
`Authentik` group `swocts-platform-admins`. New Authentik users are created in
Forgejo on first sign-in. Do not share the local `swocts` administrator password
on Unraid; it lives only in `/mnt/cache/appdata/forgejo-stack/admin.txt`.

## Clone a repository

HTTPS works on the internal network with a public Let's Encrypt certificate:

```bash
git clone https://git.swocts.com/swocts/opencyberrange-next.git opencyberrange
```

SSH clone uses the Forgejo host address (ask an administrator) on port `2222`;
`git.swocts.com` does not forward that port:

```bash
git clone ssh://git@<forgejo-host>:2222/swocts/opencyberrange-next.git opencyberrange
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

## Forgejo TLS

`git.swocts.com` uses a Let's Encrypt certificate managed by the reverse proxy.
`git.swocts.com` is a public DNS record pointing at the WAN IP, which forwards
to the proxy; if the WAN IP changes, the DNS A record must be updated or Let's
Encrypt HTTP-01 renewals will fail. Clients on the LAN rely on the internal DNS
record resolving to the reverse proxy.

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

Production is `https://<artifact-keeper-host>:19443` (self-signed, internal
only; ask an administrator for the host); the local training instance is
`https://localhost:30443`. See the
[Forgejo deployment kit](../deploy/forgejo/README.md) for the server layout and
the backup script.

### Forgejo Actions publishing

A Forgejo Actions runner is registered with the dedicated `ak-smoke` label. It
runs the manually dispatched `.forgejo/workflows/artifact-keeper-smoke.yml`
workflow, which uploads a small artifact to Artifact Keeper's `generic-local`
hosted repository and reads it back. Repository configuration:

- variable `AK_URL`: the Artifact Keeper base URL (ask an administrator)
- secret `AK_TOKEN`: service-account token restricted to `generic-local` and
  `docker-local` (read/write); rotate it through Artifact Keeper

Artifact Keeper also has a private `docker-local` repository for images built
by Forgejo Actions. The CI service account (`svc-forgejo-ci`) holds read/write
permission on `generic-local` and `docker-local` only.

## Operational notes

- Forgejo runs on Unraid under `/mnt/cache/appdata/forgejo` (SSD cache pool),
  with its stack at `/mnt/cache/appdata/forgejo-stack`. It is a single
  `codeberg.org/forgejo/forgejo:10` container capped at 2 GiB.
- Nightly backups use `deploy/forgejo/backup.sh`; copy the dump and `app.ini`
  off the Unraid host and test a restore before relying on it.
- The reverse proxy is Nginx Proxy Manager; its `git.swocts.com` proxy host
  forwards to the Forgejo host on port 3000.
- The Forgejo Actions runner runs on the Unraid host under
  `/mnt/cache/appdata/forgejo-runner` with only the `ak-smoke` label, so it does
  not pick up GitHub-hosted `ubuntu-latest` jobs from mirrored repositories.
- Never put real credentials, learner data, or production secrets in a
  repository, a commit message, or a CI variable visible to forks.
