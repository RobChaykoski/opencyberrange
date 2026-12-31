#!/usr/bin/env bash
# ==============================================================================
# OpenCyberRange in-place production update
# ==============================================================================
#
# For deployments where the repository contains the deployable platform tree:
#
#   ~/opencyberrange/platform/docker-compose.prod.yml
#   ~/opencyberrange/platform/docker-compose.adopt.yml      (optional)
#   ~/opencyberrange/platform/docker-compose.override.yml   (optional)
#
# This is the current production layout. It does not use sudo: the deploy user
# must own the checkout and be in the docker group. The existing
# ocr-platform.service drop-in owns boot ordering.
#
# The older scripts/deploy-updates.sh targets a split layout with a root
# docker-compose.yml and deployed backend/frontend directories. It will fail
# here. Use this script instead.
#
# Usage:
#   bash scripts/deploy-inplace.sh --dry-run
#   bash scripts/deploy-inplace.sh
#   bash scripts/deploy-inplace.sh --tag v5.36.0
#   bash scripts/deploy-inplace.sh --skip-wiki --skip-backup
#   bash scripts/deploy-inplace.sh --skip-labs     # do not refresh lab images
#
# ==============================================================================

set -Eeuo pipefail

REPO_DIR="${OCR_REPO_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
PLATFORM_DIR="${OCR_PLATFORM_DIR:-$REPO_DIR/platform}"
RELEASE_GPG_FINGERPRINT="${RELEASE_GPG_FINGERPRINT:-68A817762C831475F00DB54E775050A4C4921814}"
DEPLOY_VERIFY_URL="${DEPLOY_VERIFY_URL:-https://localhost}"
PROJECT_NAME="${COMPOSE_PROJECT_NAME:-opencyberrange}"

TAG=""
DRY_RUN=0
SKIP_WIKI=0
SKIP_BACKUP=0
SKIP_LABS=0
CANARY=0
FORCE=0

while [[ $# -gt 0 ]]; do
    case "$1" in
        --tag) TAG="${2:-}"; shift 2 ;;
        --dry-run) DRY_RUN=1; shift ;;
        --skip-wiki) SKIP_WIKI=1; shift ;;
        --skip-backup) SKIP_BACKUP=1; shift ;;
        --skip-labs) SKIP_LABS=1; shift ;;
        --canary) CANARY=1; shift ;;
        --force) FORCE=1; shift ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done

log() { printf '\n\033[1;34m==>\033[0m %s\n' "$*"; }
fail() { printf '\n\033[1;31mERROR:\033[0m %s\n' "$*" >&2; exit 1; }

# Recreating the backend and frontend interrupts any running lab. Refuse
# unless the operator forces it, so a deploy cannot silently end a class.
check_active_sessions() {
    local active=0 net
    # Count lab networks that still have a running container, not every network
    # named lab_*: an error or expired session can leave a bridge behind with
    # nothing attached, and treating those as active blocked deploys until
    # someone deleted them by hand.
    while read -r net; do
        [[ -n "$net" ]] || continue
        if [[ -n "$(docker ps -q --filter "network=${net}" 2>/dev/null)" ]]; then
            active=$((active + 1))
        fi
    done < <(docker network ls --format '{{.Name}}' 2>/dev/null | grep -E '^lab_' || true)
    if [[ "$active" -eq 0 || "$FORCE" == "1" ]]; then
        return 0
    fi
    log "WARNING: ${active} lab session(s) still running; recreating the platform interrupts learners."
    if [[ -t 0 ]]; then
        local answer
        read -r -p "Continue the deployment? [y/N] " answer
        [[ "$answer" =~ ^[yY] ]] || fail "Deployment cancelled. Re-run with --force in a maintenance window."
    else
        fail "Active lab sessions detected. Re-run with --force or wait for a maintenance window."
    fi
}

[[ -d "$REPO_DIR/.git" ]] || fail "Not a git checkout: $REPO_DIR"
[[ -f "$PLATFORM_DIR/docker-compose.prod.yml" ]] || fail "Missing $PLATFORM_DIR/docker-compose.prod.yml"
command -v docker >/dev/null 2>&1 || fail "docker is not installed"
docker compose version >/dev/null 2>&1 || fail "docker compose is not available"
command -v gpg >/dev/null 2>&1 || fail "gpg is required"
command -v python3 >/dev/null 2>&1 || fail "python3 is required"

if [[ -n "$(git -C "$REPO_DIR" status --porcelain --untracked-files=no)" ]]; then
    fail "Tracked files are modified. Commit, stash, or discard them before deploying."
fi

# Fetch before selecting or verifying: a freshly pushed tag is invisible to a
# checkout that has not fetched, and verification would fail on a release that
# is actually published. This is read-only with respect to the working tree.
log "Fetching tags"
git -C "$REPO_DIR" fetch --tags origin

if [[ -z "$TAG" ]]; then
    TAG="$(git -C "$REPO_DIR" tag --list 'v[0-9]*' --sort=-v:refname \
        | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1)"
fi
[[ -n "$TAG" ]] || fail "No release tag found. Pass --tag."

log "Release $TAG"
if [[ "$DRY_RUN" == "1" ]]; then
    log "Dry run: no checkout, build, or restart"
fi

log "Verifying the signed release tag"
KEY_HOME="$(mktemp -d)"
trap 'rm -rf "$KEY_HOME"' EXIT
GNUPGHOME="$KEY_HOME" gpg --batch --import "$REPO_DIR/docs/release-signing-key.asc" >/dev/null 2>&1
FINGERPRINT="$(GNUPGHOME="$KEY_HOME" gpg --with-colons --list-keys | awk -F: '/^fpr:/ {print $10; exit}')"
[[ "${FINGERPRINT^^}" == "${RELEASE_GPG_FINGERPRINT^^}" ]] || fail "Release key fingerprint mismatch: ${FINGERPRINT:-none}"
GNUPGHOME="$KEY_HOME" git -C "$REPO_DIR" verify-tag "$TAG" >/dev/null 2>&1 || fail "Tag $TAG is not signed by $RELEASE_GPG_FINGERPRINT"

if [[ "$DRY_RUN" == "0" ]]; then
    log "Checking out $TAG"
    git -C "$REPO_DIR" checkout --detach "$TAG"
fi

# The backend runs as UID 10001 and reads the mounted lab tree directly. Lab
# builds can leave root-owned files behind, so use the Docker group to restore
# read/traverse permissions before the integrity check runs.
if [[ "$DRY_RUN" == "0" ]]; then
    log "Making platform/labs readable by the backend user"
    if command -v docker >/dev/null 2>&1; then
        docker run --rm -v "$REPO_DIR/platform/labs:/labs" alpine:3.20 \
            chmod -R a+rX /labs >/dev/null 2>&1 || \
            chmod -R a+rX "$REPO_DIR/platform/labs" 2>/dev/null || true
    else
        chmod -R a+rX "$REPO_DIR/platform/labs" 2>/dev/null || true
    fi
    # The backend runs as UID 10001 and reads the mounted curriculum files
    # directly. A restrictive checkout umask (0660) leaves them unreadable by
    # the container user, which silently disables framework/chapter metadata.
    chmod a+r "$REPO_DIR"/curriculum-*.yaml 2>/dev/null || true
    chmod -R a+rX "$REPO_DIR/platform/templates" 2>/dev/null || true
fi

log "Verifying the supply-chain lock"
(cd "$REPO_DIR" && python3 scripts/supply_chain.py --check \
    --signature supply-chain.lock.json.asc \
    --gpg-public-key docs/release-signing-key.asc \
    --gpg-fingerprint "$RELEASE_GPG_FINGERPRINT")

if [[ "$DRY_RUN" == "1" ]]; then
    log "Would build the pinned helper image"
    log "Would tag rollback images pre-$TAG"
    log "Would back up the database"
    log "Would build and recreate backend and frontend from $PLATFORM_DIR"
    [[ "$SKIP_WIKI" == "1" ]] || log "Would rebuild the wiki volume"
    [[ "$SKIP_LABS" == "1" ]] || log "Would refresh changed lab images in the background"
    exit 0
fi

# Both helpers are invoked through bash, so test for readable rather than
# executable: a checkout made with a restrictive umask has mode 664 files, and
# an -x test would silently skip the pre-deploy backup and the rollback tag.
if [[ "$SKIP_BACKUP" == "0" && -f "$REPO_DIR/scripts/backup-production.sh" ]]; then
    log "Backing up the database"
    bash "$REPO_DIR/scripts/backup-production.sh"
fi

if [[ -f "$REPO_DIR/scripts/tag-release-images.sh" ]]; then
    log "Tagging rollback images pre-$TAG"
    # Pass --force through: re-deploying the same tag replaces an existing
    # rollback tag, and the helper reads FORCE from the environment. Without
    # this, a retried deploy fails the guard and the tag must be moved by hand.
    FORCE="$FORCE" bash "$REPO_DIR/scripts/tag-release-images.sh" "pre-$TAG"
fi

COMPOSE=(docker compose \
    --env-file "$PLATFORM_DIR/.env" \
    -f "$PLATFORM_DIR/docker-compose.prod.yml" \
    --project-name "$PROJECT_NAME")
[[ -f "$PLATFORM_DIR/docker-compose.adopt.yml" ]] && COMPOSE+=(-f "$PLATFORM_DIR/docker-compose.adopt.yml")
[[ -f "$PLATFORM_DIR/docker-compose.override.yml" ]] && COMPOSE+=(-f "$PLATFORM_DIR/docker-compose.override.yml")

if [[ -f "$REPO_DIR/scripts/build-helper-images.sh" ]]; then
    log "Building helper images"
    bash "$REPO_DIR/scripts/build-helper-images.sh"
fi

log "Building backend"
"${COMPOSE[@]}" build backend

log "Building frontend"
"${COMPOSE[@]}" build frontend

log "Recreating backend and frontend"
check_active_sessions
# Compose can leave an existing container on its old image when only the local
# image tag was rebuilt (the production frontend did this repeatedly). Force the
# recreate, then verify the running frontend is the image we just built.
"${COMPOSE[@]}" up -d --force-recreate backend frontend

if [[ "$SKIP_WIKI" == "0" ]]; then
    log "Rebuilding the wiki volume"
    # Build first: `compose run` would otherwise reuse a stale image and the
    # workbooks would be published without the current sanitizer.
    "${COMPOSE[@]}" --profile tools build wiki-builder
    "${COMPOSE[@]}" --profile tools run --rm wiki-builder
fi

log "Verifying $DEPLOY_VERIFY_URL"
for _ in $(seq 1 30); do
    if curl -fsSk "$DEPLOY_VERIFY_URL/api/version" >/tmp/ocr-deploy-version.json 2>/dev/null; then
        break
    fi
    sleep 2
done

VERSION="$(python3 -c 'import json,sys; print(json.load(open("/tmp/ocr-deploy-version.json"))["version"])' 2>/dev/null || true)"
[[ -n "$VERSION" ]] || fail "Version endpoint did not respond"
EXPECTED="${TAG#v}"
[[ "$VERSION" == "$EXPECTED" ]] || fail "Deployed $VERSION but expected $EXPECTED"

docker exec ocr-frontend nginx -t >/dev/null 2>&1 || fail "nginx configuration test failed"
docker ps --format '{{.Names}}' | grep -qx 'ocr-backend' || fail "ocr-backend is not running"
docker ps --format '{{.Names}}' | grep -qx 'ocr-frontend' || fail "ocr-frontend is not running"
FRONTEND_RUNNING_IMAGE="$(docker inspect --format '{{.Image}}' ocr-frontend 2>/dev/null || true)"
FRONTEND_BUILT_IMAGE="$(docker image inspect --format '{{.Id}}' ocr-frontend:latest 2>/dev/null || true)"
[[ -n "$FRONTEND_RUNNING_IMAGE" && "$FRONTEND_RUNNING_IMAGE" == "$FRONTEND_BUILT_IMAGE" ]] \
    || fail "ocr-frontend is not running the rebuilt image (running ${FRONTEND_RUNNING_IMAGE:-unknown}, built ${FRONTEND_BUILT_IMAGE:-unknown})"

if [[ "$CANARY" == "1" ]]; then
    CANARY_LAB="${OCR_CANARY_LAB:-linux-1-1-ssh-service-detection}"
    log "Running post-deploy canary ($CANARY_LAB)"
    if ! ( cd "$REPO_DIR" && python3 scripts/lab_harness.py --lab "$CANARY_LAB" --runs 1 --no-build ); then
        fail "Canary lab '$CANARY_LAB' failed; containers are up but the spawn/solve path is broken."
    fi
fi

# Tool requirements can change without any lab.yaml changing (the central
# lab-tools file), and a full discover_labs sync is heavier than a deploy needs.
log "Syncing lab tool metadata"
if docker exec ocr-backend python -m app.scripts.sync_lab_tools; then
    log "Lab tool metadata current"
else
    log "WARNING: lab tool metadata sync failed; new tool requirements may not appear in the UI"
fi

log "Deployment complete: $VERSION"
log "Rollback: retag pre-$TAG images to latest and run: ${COMPOSE[*]} up -d --force-recreate backend frontend"

# Lab images are built from the repository, not from the platform image, and
# they persist across deploys. Without this refresh a lab code change keeps
# running the previous image until someone rebuilds by hand: that is how an AI
# lab shipped a stale prompt path while its workbook and test expected the new
# one. `--changed` compares each lab's content hash (lab dir plus every build
# context) with the last build manifest and skips unchanged labs. Building an
# image does not touch running containers, so this is safe during a session.
if [[ "$SKIP_LABS" != "1" ]]; then
    LAB_LOG="${OCR_LAB_PREBUILD_LOG:-/tmp/ocr-lab-prebuild.log}"
    nohup bash "$REPO_DIR/scripts/prebuild-labs.sh" --changed --parallel 2 \
        >"$LAB_LOG" 2>&1 &
    log "Refreshing changed lab images in the background (log: $LAB_LOG)"
fi
