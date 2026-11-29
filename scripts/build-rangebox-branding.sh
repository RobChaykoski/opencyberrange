#!/usr/bin/env bash
# Refresh the SWOCTS wallpaper in the RangeBox image without rebuilding Kali.
#
# The canonical RangeBox/Dockerfile bakes this wallpaper too. This overlay is
# for hosts that already have opencyberrange/rangebox:lite and only need the
# branding layer. It retags the base image in place; running RangeBox
# containers keep the old wallpaper until they are relaunched.
#
# Usage:
#   bash scripts/build-rangebox-branding.sh
#   RANGEBOX_IMAGE=opencyberrange/rangebox:lite bash scripts/build-rangebox-branding.sh
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${RANGEBOX_IMAGE:-opencyberrange/rangebox:lite}"

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  echo "error: base image $IMAGE is not present; build RangeBox/Dockerfile first" >&2
  exit 1
fi

docker build \
  --file "$REPO_DIR/RangeBox/branding.Dockerfile" \
  --tag "$IMAGE" \
  "$REPO_DIR/RangeBox"

echo "branded $IMAGE"
docker image inspect "$IMAGE" --format 'image {{.Id}} created {{.Created}}'
