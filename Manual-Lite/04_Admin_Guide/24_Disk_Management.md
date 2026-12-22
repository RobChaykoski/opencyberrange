# Disk Management

Lab images and Docker build cache accumulate over time and fill the host disk. Disk Management shows what Docker is using and lets you reclaim space by pruning unused images and build cache. You open it when the host is low on disk or when a stale cached image is hiding a Dockerfile change.

## Prerequisites

- An admin account. See [Admin Panel Overview](01_Admin_Panel_Overview.md).

## Where it lives

Disk Management is a modal reachable from the **Exercise library** tab and from
the **System health** tab; it is not a standalone screen. Open either tab in the
Admin Panel and click the **Disk Management** button in the panel header. The
**System health** tab also shows a **Host disk** card with total, used, free,
and percent used.

## Steps

1. Open the **Exercise library** tab (`/admin?tab=exercises`) or **System
   health** tab (`/admin?tab=system`) from the Admin Panel.
2. Click **Disk Management** in the panel header to open the modal.
3. Read the four usage cards: **Images**, **Build Cache**, **Containers**, and **Volumes**. Each shows total size and how much is reclaimable.
4. Click **Prune Images** to remove dangling and superseded images and older
   `pre-*` rollback tags. The newest rollback tag for each repository is kept, as
   are images used by a running container. Exercises rebuild on their next
   launch.
5. Click **Prune Cache** to remove cached build layers. Future builds run longer because layers rebuild from scratch.
6. Click **Refresh** to recompute usage, or **Close** to dismiss the modal.

<figure markdown>

![Disk Management modal showing usage cards and prune buttons](img/admin-disk.png)

<figcaption>The Disk Management modal with Images, Build Cache, Containers, and Volumes usage cards and the prune actions.</figcaption>
</figure>

## What you should see

After a prune, the usage cards drop to reflect the reclaimed space. The button shows "Pruning..." while the operation runs.

!!! warning "Pruning forces rebuilds"
    Both prune actions are destructive to caches. The next spawn or build of an affected exercise is slower because images and layers rebuild. Run a prune when you need space, not as routine maintenance. Do not run a host-level `docker image prune -a`; it removes prebuilt lab images.

!!! tip "Per-exercise image cleanup is separate"
    To clear the cached image for one exercise only, use the **Delete cached Docker images** action on that exercise's row in the Exercises list rather than pruning everything. The host disk usage also appears on the **System** tab **Host disk** card.

## Container logs

OCR platform containers use bounded `json-file` logging on both the production
and development Compose files (`max-size=10m`, `max-file=3`). A long-running lab
or debug session cannot fill the host disk through container logs alone. Lab
containers follow the same log rotation settings where they are created by the
platform.

## If the modal cannot load usage

Disk Management asks the Docker socket proxy for `/system/df`. The proxy must
allow read-only `SYSTEM` accounting:

```yaml
docker-socket-proxy:
  environment:
    SYSTEM: 1
    BUILD: 0   # keep builds off
```

`SYSTEM` is read-only usage accounting; it does not allow image builds or
container changes. After upgrading a deployment that predates this setting,
recreate the proxy:

```bash
docker compose -f platform/docker-compose.prod.yml up -d docker-socket-proxy
```

If the proxy still denies the request, the modal reports that disk usage is
unavailable. Check the proxy log and confirm `SYSTEM=1` is present in
`docker inspect ocr-docker-proxy --format '{{json .Config.Env}}'`. Do not enable
`BUILD` just to fix this panel.
