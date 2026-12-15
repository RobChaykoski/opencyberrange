#!/bin/bash
# Forgejo backup for Unraid User Scripts.
# Saves a full dump plus app.ini, keeps 14 days, and prints the offsite copy command.
set -euo pipefail

STAMP="$(date +%F-%H%M)"
BACKUP_DIR="${BACKUP_DIR:-/mnt/user/backups/forgejo}"
CONTAINER="${CONTAINER:-forgejo}"
KEEP_DAYS="${KEEP_DAYS:-14}"

mkdir -p "$BACKUP_DIR"

# Full dump (repositories, database, attachments, LFS) inside the container.
docker exec -u git "$CONTAINER" forgejo dump \
  -c /data/gitea/conf/app.ini \
  -f "/tmp/forgejo-$STAMP.zip"
docker cp "$CONTAINER:/tmp/forgejo-$STAMP.zip" "$BACKUP_DIR/forgejo-$STAMP.zip"
docker exec -u git "$CONTAINER" rm -f "/tmp/forgejo-$STAMP.zip"

# Configuration is not in the dump; keep it beside it.
cp /mnt/user/appdata/forgejo/gitea/conf/app.ini "$BACKUP_DIR/app-$STAMP.ini"

find "$BACKUP_DIR" -maxdepth 1 -name 'forgejo-*.zip' -mtime +"$KEEP_DAYS" -delete
find "$BACKUP_DIR" -maxdepth 1 -name 'app-*.ini' -mtime +"$KEEP_DAYS" -delete

echo "Backup written to $BACKUP_DIR (forgejo-$STAMP.zip)"
echo "Copy off-host, then test restore on a throwaway container before relying on it."
