#!/bin/bash
# ==============================================================================
# OpenCyberRange — Update Deployment
# ==============================================================================
#
# Pulls latest changes and applies platform updates (backend, frontend, DB).
# Typically called from setup-range-server.sh Update menu option.
#
# USAGE:
#   sudo bash deploy-updates.sh              # Deploy everything
#   sudo bash deploy-updates.sh --platform   # Deploy platform only
#   sudo bash deploy-updates.sh --dry-run    # Preview without changes
#
# ==============================================================================

set -Eeuo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m' # No Color

# Configuration
# Detect actual user's home directory even when running with sudo
if [ -n "${SUDO_USER:-}" ]; then
    ACTUAL_HOME=$(getent passwd "$SUDO_USER" | cut -d: -f6)
else
    ACTUAL_HOME="$HOME"
fi
PLATFORM_DIR="${OCR_PLATFORM_DIR:-$ACTUAL_HOME/opencyberrange}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="$PLATFORM_DIR/.backups"
LOG_FILE="$REPO_DIR/scripts/deploy.log"
STATE_FILE="$REPO_DIR/scripts/.update-state"

# Keep the deploy log bounded without depending on logrotate. Rotation happens
# before the first write, so the current run always starts in a fresh file.
rotate_log_file() {
    local file="$1"
    local max_bytes="${OCR_LOG_MAX_BYTES:-10485760}"
    [ -f "$file" ] || return 0
    local size
    size=$(stat -c %s "$file" 2>/dev/null || echo 0)
    [ "$size" -ge "$max_bytes" ] || return 0
    local i
    for i in 3 2 1; do
        if [ -f "${file}.${i}" ]; then
            mv -f "${file}.${i}" "${file}.$((i + 1))"
        fi
    done
    mv -f "$file" "${file}.1"
}
rotate_log_file "$LOG_FILE"

# Release trust anchor. The update must verify a signed tag before it checks
# out or applies any pulled code. The public key is checked against this
# fingerprint, so replacing the key file in a compromised tree cannot widen
# trust.
RELEASE_FINGERPRINT_PINNED="68A817762C831475F00DB54E775050A4C4921814"
RELEASE_GPG_FINGERPRINT="${RELEASE_GPG_FINGERPRINT:-$RELEASE_FINGERPRINT_PINNED}"
DEPLOY_TAG="${DEPLOY_TAG:-}"
ALLOW_UNSIGNED_MAIN="${ALLOW_UNSIGNED_MAIN:-0}"
ALLOW_UNSIGNED_ZIP="${ALLOW_UNSIGNED_ZIP:-0}"
SUPPLY_CHAIN_STRICT="${SUPPLY_CHAIN_STRICT:-1}"
VERIFIED_RELEASE_REF=""
VERIFIED_RELEASE_SHA=""
OCR_RELEASE_GNUPGHOME=""

# Default options
DEPLOY_PLATFORM=false
DRY_RUN=false
PREBUILD_IMAGES=false
FORCE=false
LIST_BACKUPS=false
CANARY=false

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --platform|--vpn|--all)
            DEPLOY_PLATFORM=true
            shift
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --prebuild)
            PREBUILD_IMAGES=true
            shift
            ;;
        --force|--yes)
            FORCE=true
            shift
            ;;
        --list-backups)
            LIST_BACKUPS=true
            shift
            ;;
        --canary)
            CANARY=true
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Usage: $0 [--platform] [--all] [--dry-run] [--prebuild] [--force] [--list-backups] [--canary]"
            exit 1
            ;;
    esac
done

# If no options specified, default to deploying everything
if [ "$DEPLOY_PLATFORM" = false ]; then
    DEPLOY_PLATFORM=true
fi

# In-place layout hand-off. When the checkout carries platform/docker-compose.prod.yml
# and no root docker-compose.yml, this host is the in-place production install.
# This script targets the older split layout and would fail its preflight, so
# run the matching updater with the same intent. Under sudo it drops privileges:
# deploy-inplace.sh deliberately runs as the checkout owner so the build and the
# git checkout do not leave root-owned files behind.
if [ -f "$REPO_DIR/platform/docker-compose.prod.yml" ] && [ ! -f "$PLATFORM_DIR/docker-compose.yml" ]; then
    if [ "$LIST_BACKUPS" = true ]; then
        ls -1dt "$BACKUP_DIR"/* 2>/dev/null | head -20
        exit 0
    fi
    INPLACE="$REPO_DIR/scripts/deploy-inplace.sh"
    if [ -f "$INPLACE" ]; then
        echo -e "${YELLOW}[warn] This host uses the in-place platform/ layout."
        echo "  deploy-updates.sh targets the older split layout; handing over to scripts/deploy-inplace.sh."
        inplace_args=()
        [ "$DRY_RUN" = true ] && inplace_args+=(--dry-run)
        [ "$FORCE" = true ] && inplace_args+=(--force)
        [ "$CANARY" = true ] && inplace_args+=(--canary)
        [ -n "${DEPLOY_TAG:-}" ] && inplace_args+=(--tag "$DEPLOY_TAG")
        if [ -n "${SUDO_USER:-}" ] && [ "$(id -u)" -eq 0 ]; then
            exec sudo -u "$SUDO_USER" -H bash "$INPLACE" "${inplace_args[@]+"${inplace_args[@]}"}"
        else
            exec bash "$INPLACE" "${inplace_args[@]+"${inplace_args[@]}"}"
        fi
    fi
    echo -e "${RED}[error] This host uses the in-place platform/ layout but scripts/deploy-inplace.sh is missing.${NC}"
    exit 1
fi

# Logging function
log() {
    echo -e "$1" | tee -a "$LOG_FILE"
}

# Error handling
error_exit() {
    log "${RED}ERROR: $1${NC}"
    exit 1
}

# Surface the failing line in the deploy log instead of a bare exit.
trap 'code=$?; log "${RED}[fail] ${BASH_SOURCE[0]}:${LINENO}: ${BASH_COMMAND} (exit ${code})${NC}"' ERR

# Pre-flight checks
preflight_checks() {
    if [ "${RELEASE_GPG_FINGERPRINT^^}" != "${RELEASE_FINGERPRINT_PINNED^^}" ]; then
        log "${YELLOW}[warn] RELEASE_GPG_FINGERPRINT is overridden (${RELEASE_GPG_FINGERPRINT}); the pinned key is ${RELEASE_FINGERPRINT_PINNED}.${NC}"
    fi

    local avail_kb
    avail_kb=$(df -Pk "$PLATFORM_DIR" 2>/dev/null | awk 'NR==2 {print $4}')
    if [ -n "${avail_kb:-}" ]; then
        if [ "$avail_kb" -lt 5242880 ]; then
            error_exit "Less than 5 GB free on the platform volume; an update needs room for a build and a backup."
        elif [ "$avail_kb" -lt 10485760 ]; then
            log "${YELLOW}[warn] Less than 10 GB free on the platform volume; build and backup may not both fit.${NC}"
        fi
    fi
    log "${BLUE}Running pre-flight checks...${NC}"
    # Check if running on server
    if [ ! -d "$PLATFORM_DIR" ]; then
        error_exit "Platform directory not found: $PLATFORM_DIR\nThis script must be run on the lab platform server."
    fi
    
    # Check if git repo (optional - ZIP downloads work too)
    if [ ! -d "$REPO_DIR/.git" ]; then
        log "${YELLOW}[warn] Not a git repository - assuming ZIP download${NC}"
        log "${YELLOW}  Make sure you've extracted the latest ZIP before running updates${NC}"
    fi
    
    # Check if docker is available
    if ! command -v docker &> /dev/null; then
        error_exit "Docker is not installed or not in PATH"
    fi
    
    # Check if docker compose is available
    if ! docker compose version &> /dev/null; then
        error_exit "Docker Compose is not available"
    fi
    
    # Check if we're in the platform directory for docker compose
    if [ ! -f "$PLATFORM_DIR/docker-compose.yml" ]; then
        error_exit "docker-compose.yml not found in $PLATFORM_DIR"
    fi
    
    log "${GREEN}[ok] Pre-flight checks passed${NC}"
}

# Verify the reviewed supply-chain lock before copying or rebuilding.
verify_supply_chain() {
    if [ ! -f "$REPO_DIR/supply-chain.lock.json" ]; then
        log "${YELLOW}[warn] supply-chain.lock.json not found; skipping hash verification${NC}"
        if [ "${SUPPLY_CHAIN_STRICT:-0}" = "1" ]; then
            error_exit "SUPPLY_CHAIN_STRICT=1 but supply-chain.lock.json is missing"
        fi
        return 0
    fi
    if ! command -v python3 &> /dev/null; then
        error_exit "python3 is required to verify supply-chain.lock.json"
    fi
    if ! command -v gpg &> /dev/null; then
        error_exit "gpg is required to verify the release signature on supply-chain.lock.json"
    fi
    log "${BLUE}Verifying supply-chain hashes and signature...${NC}"
    if ! (cd "$REPO_DIR" && python3 scripts/supply_chain.py --check --signature supply-chain.lock.json.asc --gpg-public-key docs/release-signing-key.asc --gpg-fingerprint 68A817762C831475F00DB54E775050A4C4921814); then
        error_exit "Supply-chain verification failed. Review the drift, then run scripts/supply_chain.py --update only for an intentional change."
    fi
    log "${GREEN}[ok] Supply-chain hashes and signature match${NC}"

    if [ -f "$REPO_DIR/scripts/check-malware-governance.py" ]; then
        log "${BLUE}Checking malware-lab governance...${NC}"
        if ! (cd "$REPO_DIR" && python3 scripts/check-malware-governance.py); then
            error_exit "Malware-lab governance check failed. Do not deploy an ungoverned sample."
        fi
    fi
    if [ -f "$REPO_DIR/scripts/check-minor-safe.py" ]; then
        log "${BLUE}Checking minor-safe defaults and Beginning Cybersecurity wiki scope...${NC}"
        if ! (cd "$REPO_DIR" && python3 scripts/check-minor-safe.py); then
            error_exit "Minor-safe check failed. Do not deploy live or adult content to the Beginning Cybersecurity stream."
        fi
    fi
}

# Refuse to interrupt live classes unless the operator forces it.
check_active_sessions() {
    local active
    active=$(docker network ls --format '{{.Name}}' 2>/dev/null | grep -cE '^lab_' || true)
    if [ "${active:-0}" -eq 0 ] || [ "$FORCE" = true ]; then
        return 0
    fi
    log "${YELLOW}[warn] ${active} active lab network(s) detected. A rebuild interrupts learners.${NC}"
    if [ -t 0 ]; then
        local answer
        read -r -p "Continue the update? [y/N] " answer
        case "$answer" in
            [yY]*) ;;
            *) error_exit "Update cancelled. Re-run with --force during a maintenance window." ;;
        esac
    else
        error_exit "Active lab sessions detected. Re-run with --force or wait for a maintenance window."
    fi
}

# Prove the spawn/solve path after a deploy. Containers being "up" does not
# mean a lab can start and yield its flag.
run_canary() {
    local lab="${OCR_CANARY_LAB:-linux-1-1-ssh-service-detection}"
    log "${BLUE}Running post-deploy canary ($lab)...${NC}"

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would run the canary lab${NC}"
        return 0
    fi
    if ! command -v python3 >/dev/null 2>&1; then
        log "${YELLOW}[warn] python3 not found; skipping the canary${NC}"
        return 0
    fi

    if ( cd "$REPO_DIR" && python3 scripts/lab_harness.py --lab "$lab" --runs 1 --no-build ); then
        log "${GREEN}[ok] Canary lab passed${NC}"
    else
        error_exit "Canary lab '$lab' failed; containers are up but the spawn/solve path is broken."
    fi
}

# List update snapshots, newest first, with size and whether a DB dump exists.
list_backups() {
    log "${BLUE}Update backups in $BACKUP_DIR${NC}"
    if [ ! -d "$BACKUP_DIR" ]; then
        log "No backups directory yet"
        return 0
    fi
    local found=0 dir name size db
    while IFS= read -r dir; do
        [ -n "$dir" ] || continue
        name=$(basename "$dir")
        size=$(du -sh "$dir" 2>/dev/null | cut -f1)
        if [ -f "$dir/db.dump" ]; then db="db"; else db="no-db"; fi
        printf '  %-18s %6s  %s\n' "$name" "${size:-?}" "$db"
        found=$((found + 1))
    done < <(ls -1dt "$BACKUP_DIR"/*/ 2>/dev/null || true)
    [ "$found" -gt 0 ] || log "No backups found"
}

# Create backup
create_backup() {
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_path="$BACKUP_DIR/$timestamp"
    
    log "${BLUE}Creating backup at $backup_path...${NC}" >&2
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would create backup at $backup_path${NC}" >&2
        return 0
    fi
    
    mkdir -p "$backup_path"
    chmod 700 "$backup_path"
    
    # Backup critical files
    if [ -f "$PLATFORM_DIR/.env" ]; then
        cp "$PLATFORM_DIR/.env" "$backup_path/.env"
    fi
    
    if [ -d "$PLATFORM_DIR/backend" ]; then
        cp -r "$PLATFORM_DIR/backend" "$backup_path/backend"
    fi
    
    if [ -d "$PLATFORM_DIR/frontend" ]; then
        cp -r "$PLATFORM_DIR/frontend" "$backup_path/frontend"
    fi

    # The erasure suppression ledger lives on the /workbook volume, not in the
    # database or the source tree. Copy it so a rollback cannot resurrect a
    # deleted account.
    if docker ps --format '{{.Names}}' 2>/dev/null | grep -q '^ocr-backend$'; then
        docker cp ocr-backend:/workbook/erasure-ledger.jsonl \
            "$backup_path/erasure-ledger.jsonl" 2>/dev/null || true
    fi

    # The database is not in the file tree. Without a dump a rollback restores
    # old code against new schema and data, which is worse than no rollback.
    if docker ps --format '{{.Names}}' 2>/dev/null | grep -q '^ocr-db$'; then
        if docker exec ocr-db pg_dump \
                -U "${POSTGRES_USER:-labuser}" \
                -d "${POSTGRES_DB:-labdb}" -Fc \
                > "$backup_path/db.dump" 2>/dev/null; then
            log "${GREEN}[ok] Database dump written${NC}" >&2
        else
            log "${YELLOW}[warn] Database dump failed; backup contains files only${NC}" >&2
        fi
    fi
    
    log "${GREEN}[ok] Backup created${NC}" >&2
    # Keep the last BACKUP_KEEP update snapshots; a full backend+frontend copy
    # per update otherwise fills the disk over a year.
    local keep="${BACKUP_KEEP:-10}"
    if [ -d "$BACKUP_DIR" ]; then
        ls -1dt "$BACKUP_DIR"/*/ 2>/dev/null \
            | tail -n +$((keep + 1)) \
            | xargs -r rm -rf
    fi
    echo "$backup_path"
}

# Fetch and verify a signed release tag before touching the working tree.
#
# `git pull` followed by a hash check is not a trust boundary: the verifier,
# the public key, and the lock all come from the tree being verified. Fetch the
# tag first, prove the signing key is the pinned release key, verify the tag,
# and only then check it out. The supply-chain check then runs on a tree whose
# provenance is already established.
git_owner() {
    if [ "$EUID" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
        sudo -u "$SUDO_USER" git -C "$REPO_DIR" "$@"
    else
        git -C "$REPO_DIR" "$@"
    fi
}

load_release_key() {
    command -v gpg >/dev/null 2>&1 || error_exit "gpg is required to verify the release tag"
    local key_file="$REPO_DIR/docs/release-signing-key.asc"
    [ -f "$key_file" ] || error_exit "Release public key missing: $key_file"

    local key_home
    key_home=$(mktemp -d)
    chmod 700 "$key_home"
    OCR_RELEASE_GNUPGHOME="$key_home"

    local fingerprint
    fingerprint=$(GNUPGHOME="$key_home" gpg --batch --with-colons \
        --import-options show-only --import "$key_file" 2>/dev/null \
        | awk -F: '/^fpr:/ {print $10; exit}')
    if [ -z "$fingerprint" ]; then
        fingerprint=$(GNUPGHOME="$key_home" gpg --batch --show-keys --with-colons \
            "$key_file" 2>/dev/null | awk -F: '/^fpr:/ {print $10; exit}')
    fi
    if [ "${fingerprint^^}" != "${RELEASE_GPG_FINGERPRINT^^}" ]; then
        rm -rf "$key_home"
        error_exit "Release key fingerprint mismatch: got ${fingerprint:-none}, expected $RELEASE_GPG_FINGERPRINT"
    fi
    if ! GNUPGHOME="$key_home" gpg --batch --import "$key_file" >/dev/null 2>&1; then
        rm -rf "$key_home"
        error_exit "Could not import the release public key"
    fi
}

verify_release_tag() {
    local tag="$1"
    local output
    if ! output=$(GNUPGHOME="$OCR_RELEASE_GNUPGHOME" \
        git -c safe.directory="$REPO_DIR" -C "$REPO_DIR" verify-tag "$tag" 2>&1); then
        error_exit "Release tag $tag is not signed or its signature is invalid:\n$output"
    fi
    # Parse the signer fingerprint from the "using ... key <fpr>" line. Do not
    # search the whole output: a tag signed by an attacker key whose UID embeds
    # the release fingerprint would otherwise pass a substring check.
    local signer
    signer=$(printf '%s\n' "$output" \
        | sed -n 's/.*using .* key \([0-9A-Fa-f]\{40\}\).*/\1/p' \
        | head -n 1)
    if [ -z "$signer" ] || [ "${signer^^}" != "${RELEASE_GPG_FINGERPRINT^^}" ]; then
        error_exit "Release tag $tag was signed by ${signer:-an unknown key}, not $RELEASE_GPG_FINGERPRINT"
    fi
    log "${GREEN}[ok] Release tag $tag is signed by $RELEASE_GPG_FINGERPRINT${NC}"
}

fetch_and_verify_release() {
    if [ ! -d "$REPO_DIR/.git" ]; then
        if [ "${ALLOW_UNSIGNED_ZIP:-0}" != "1" ]; then
            error_exit "ZIP updates are not signature-verified. Set ALLOW_UNSIGNED_ZIP=1 only for a controlled offline update."
        fi
        log "${YELLOW}[warn] ZIP update allowed without a signed tag (ALLOW_UNSIGNED_ZIP=1)${NC}"
        return 0
    fi

    log "${BLUE}Fetching release tags...${NC}"
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would fetch tags and verify the release signature${NC}"
        return 0
    fi

    git_owner fetch --tags --prune
    local tag="${DEPLOY_TAG:-}"
    if [ -z "$tag" ]; then
        tag=$(git_owner tag --list 'v*' --sort=-v:refname \
        | grep -viE -- '-(rc|beta|alpha|pre|preview|dev)[0-9.]*$' \
        | head -1)
    fi
    if [ -z "$tag" ]; then
        if [ "${ALLOW_UNSIGNED_MAIN:-0}" = "1" ]; then
            log "${YELLOW}[warn] No release tag found; ALLOW_UNSIGNED_MAIN=1 permits an unsigned main update${NC}"
            VERIFIED_RELEASE_REF=""
            return 0
        fi
        error_exit "No signed release tag found. Set DEPLOY_TAG or ALLOW_UNSIGNED_MAIN=1 for a controlled development update."
    fi

    load_release_key
    # Resolve the tag object, verify that exact object, then bind the checkout
    # to its commit so a tag moved between verification and checkout cannot run
    # unverified code.
    local tag_object
    tag_object=$(git_owner rev-parse "$tag")
    verify_release_tag "$tag_object"
    VERIFIED_RELEASE_REF="$tag"
    VERIFIED_RELEASE_SHA=$(git_owner rev-parse "$tag_object^{commit}")
}

checkout_verified_release() {
    if [ ! -d "$REPO_DIR/.git" ] || [ "$DRY_RUN" = true ]; then
        return 0
    fi

    if [ -n "$VERIFIED_RELEASE_SHA" ]; then
        log "${BLUE}Checking out verified release $VERIFIED_RELEASE_REF ($VERIFIED_RELEASE_SHA)...${NC}"
        git_owner checkout --detach "$VERIFIED_RELEASE_SHA"
    elif [ -n "$VERIFIED_RELEASE_REF" ]; then
        log "${BLUE}Checking out verified release $VERIFIED_RELEASE_REF...${NC}"
        git_owner checkout --detach "$VERIFIED_RELEASE_REF"
    else
        log "${YELLOW}[warn] Updating unsigned main because ALLOW_UNSIGNED_MAIN=1${NC}"
        git_owner pull --ff-only
    fi

    if [ "$EUID" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
        chown -R "$SUDO_USER:$SUDO_USER" "$REPO_DIR/.git" 2>/dev/null || true
    fi
    chmod -R a+rX "$REPO_DIR/platform/labs" "$REPO_DIR/templates" 2>/dev/null || true
    chmod a+r "$REPO_DIR"/curriculum-*.yaml 2>/dev/null || true

    if [ -n "${OCR_RELEASE_GNUPGHOME:-}" ]; then
        rm -rf "$OCR_RELEASE_GNUPGHOME"
        OCR_RELEASE_GNUPGHOME=""
    fi
}

# Backwards-compatible entry point used by main().
git_pull() {
    fetch_and_verify_release
    checkout_verified_release
}

# Apply platform update
apply_platform_update() {
    log "${BLUE}Applying platform update...${NC}"
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would copy platform files to $PLATFORM_DIR${NC}"
        return 0
    fi
    
    # Copy backend files
    # NOTE: rsync runs as root to handle root-owned __pycache__ files
    # created by Docker containers, then chown restores real user ownership.
    if [ -d "$REPO_DIR/platform/backend" ]; then
        log "Copying backend files..."
        if command -v rsync &> /dev/null; then
            # backups/ and the external-dataset cache are runtime state owned by
            # the container user. Everything else under app/data (pathways,
            # question banks, integrity manifest, threat snapshots) is release
            # content and must track the checked-out tag.
            rsync -rlpt --delete \
                --exclude='__pycache__' \
                --exclude='backups' \
                --exclude='run-state' \
                --exclude='app/data/external-datasets/cache' \
                "$REPO_DIR/platform/backend/" "$PLATFORM_DIR/backend/"
        else
            find "$REPO_DIR/platform/backend" -mindepth 1 -maxdepth 1 \
                -name backups -prune -o \
                -exec cp -r {} "$PLATFORM_DIR/backend/" \;
        fi
        if [ "$EUID" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
            chown -R "$SUDO_USER:$SUDO_USER" "$PLATFORM_DIR/backend/"
        fi
    else
        error_exit "Platform backend directory not found"
    fi

    # Copy frontend files
    if [ -d "$REPO_DIR/platform/frontend" ]; then
        log "Copying frontend files..."
        if command -v rsync &> /dev/null; then
            # Never sync wiki/ from the repo. The deployed build context holds
            # the real wiki tree, built by platform/scripts/deploy-wiki.sh from
            # wikis.yaml and courses.json. The copy in the repo is a stale
            # fragment with no course/ or range/ subdirectory, so --delete would
            # take out every course and range wiki and the next image build
            # would bake the loss in. Course workbooks vanished this way once
            # already and it surfaced as a student unable to open a workbook.
            rsync -rlpt --delete --exclude='__pycache__' --exclude='wiki' \
                "$REPO_DIR/platform/frontend/" "$PLATFORM_DIR/frontend/"
        else
            # Same exclusion as the rsync path above: the repo's wiki/ is a
            # stale fragment and must not land on top of the built tree.
            find "$REPO_DIR/platform/frontend" -mindepth 1 -maxdepth 1 \
                -name wiki -prune -o -exec cp -r {} "$PLATFORM_DIR/frontend/" \;
        fi
        if [ "$EUID" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
            chown -R "$SUDO_USER:$SUDO_USER" "$PLATFORM_DIR/frontend/"
        fi
    else
        error_exit "Platform frontend directory not found"
    fi

    # Copy db files (ensure-db-password entrypoint wrapper)
    if [ -d "$REPO_DIR/platform/db" ]; then
        log "Copying db files..."
        mkdir -p "$PLATFORM_DIR/db"
        if command -v rsync &> /dev/null; then
            rsync -rlpt "$REPO_DIR/platform/db/" "$PLATFORM_DIR/db/"
        else
            cp -r "$REPO_DIR/platform/db/"* "$PLATFORM_DIR/db/" 2>/dev/null || true
        fi
        chmod +x "$PLATFORM_DIR/db/"*.sh 2>/dev/null || true
        if [ "$EUID" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
            chown -R "$SUDO_USER:$SUDO_USER" "$PLATFORM_DIR/db/"
        fi
    fi
    
    # Initialize database schema (idempotent - safe to run multiple times)
    if [ -f "$REPO_DIR/platform/scripts/init_database.sh" ]; then
        log "Initializing database schema..."
        cd "$PLATFORM_DIR"
        chmod +x "$REPO_DIR/platform/scripts/init_database.sh"
        bash "$REPO_DIR/platform/scripts/init_database.sh" || error_exit "Database initialization failed"
    fi
    
    # Fix ownership if scripts were previously created by root/Docker
    if [ -d "$PLATFORM_DIR/backend/app/scripts" ] && [ -n "${SUDO_USER:-}" ]; then
        chown -R "$SUDO_USER:$SUDO_USER" "$PLATFORM_DIR/backend/app/scripts" 2>/dev/null || true
    fi
    
    log "${GREEN}[ok] Platform update applied${NC}"
}


# Patch docker-compose.yml to add the db password sync entrypoint
# This is a one-time migration for installations created before this fix.
patch_docker_compose() {
    local compose_file="$PLATFORM_DIR/docker-compose.yml"

    if [ ! -f "$compose_file" ]; then
        return 0
    fi

    # Skip if already patched
    if grep -q "ensure-db-password.sh" "$compose_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.yml already has password sync entrypoint${NC}"
        return 0
    fi

    log "Patching docker-compose.yml with db password sync entrypoint..."

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would patch docker-compose.yml${NC}"
        return 0
    fi

    # Add entrypoint line after "container_name: ocr-db"
    sed -i.bak '/container_name: ocr-db/a\    entrypoint: ["/usr/local/bin/ensure-db-password.sh"]' "$compose_file"

    # Add volume mount for the entrypoint script after the postgres_data volume line
    sed -i.bak '/postgres_data:\/var\/lib\/postgresql\/data/a\      - ./db/ensure-db-password.sh:/usr/local/bin/ensure-db-password.sh:ro' "$compose_file"

    log "${GREEN}[ok] docker-compose.yml patched with password sync entrypoint${NC}"
}

# Patch docker-compose.yml to add workbook/wiki shared volumes.
# Enables the backend to build the wiki (mkdocs) and share output with nginx.
patch_workbook_volumes() {
    local compose_file="$PLATFORM_DIR/docker-compose.yml"

    if [ ! -f "$compose_file" ]; then
        return 0
    fi

    # Skip if already patched
    if grep -q "workbook_data" "$compose_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.yml already has workbook volumes${NC}"
        return 0
    fi

    log "Patching docker-compose.yml with workbook/wiki volumes..."

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would patch docker-compose.yml with workbook volumes${NC}"
        return 0
    fi

    # Add workbook + wiki volumes to backend service (after the /labs:ro line)
    sed -i.bak '/\${LABS_HOST_PATH}:\/labs:ro/a\      - workbook_data:/workbook\n      - wiki_html:/wiki_output' "$compose_file"

    # Add wiki volume to frontend service (before depends_on: backend)
    sed -i.bak '/container_name: ocr-frontend/a\    volumes:\n      - wiki_html:/usr/share/nginx/wiki' "$compose_file"

    # Add named volumes at the end (after postgres_data:)
    sed -i.bak '/postgres_data:/a\  workbook_data:\n  wiki_html:' "$compose_file"

    log "${GREEN}[ok] docker-compose.yml patched with workbook/wiki volumes${NC}"
}

# Patch docker-compose.yml to add the wiki_courses shared volume.
# Enables per-course wiki builds (admin, winpt, linpt, etc.) shared between
# the backend builder and the nginx frontend.
patch_wiki_courses_volume() {
    local compose_file="$PLATFORM_DIR/docker-compose.yml"

    if [ ! -f "$compose_file" ]; then
        return 0
    fi

    # The current production stack uses a single wiki_data volume and a
    # wiki-builder profile. Do not add the legacy wiki_courses/wiki_html scheme.
    if grep -q "wiki_data" "$compose_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.yml already uses the wiki_data volume${NC}"
        return 0
    fi

    # Skip if already patched
    if grep -q "wiki_courses" "$compose_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.yml already has wiki_courses volume${NC}"
        return 0
    fi

    log "Patching docker-compose.yml with wiki_courses volume..."

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would patch docker-compose.yml with wiki_courses volume${NC}"
        return 0
    fi

    # Add wiki_courses volume to backend service (after wiki_html line)
    sed -i.bak '/wiki_html:\/wiki_output/a\      - wiki_courses:/wiki_courses' "$compose_file"

    # Add wiki_courses volume to frontend service (after wiki_html line)
    sed -i.bak '/wiki_html:\/usr\/share\/nginx\/wiki$/a\      - wiki_courses:/usr/share/nginx/wiki-courses' "$compose_file"

    # Add named volume at the end (after wiki_html:)
    sed -i.bak '/^  wiki_html:$/a\  wiki_courses:' "$compose_file"

    log "${GREEN}[ok] docker-compose.yml patched with wiki_courses volume${NC}"
}

# Ensure existing deployments get the shared Redis rate-limit service without
# rewriting operator-managed compose files. Fresh installs include Redis in the
# generated compose file; this override covers upgrades from older installs.
patch_redis_service() {
    local compose_file="$PLATFORM_DIR/docker-compose.yml"
    local override_file="$PLATFORM_DIR/docker-compose.override.yml"

    if [ ! -f "$compose_file" ]; then
        return 0
    fi

    if grep -q '^  redis:' "$compose_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.yml already has Redis${NC}"
        return 0
    fi

    if [ -f "$override_file" ] && grep -q '^  redis:' "$override_file" 2>/dev/null; then
        log "${GREEN}[ok] docker-compose.override.yml already has Redis${NC}"
        return 0
    fi

    if [ -f "$override_file" ]; then
        log "${YELLOW}[warn] docker-compose.override.yml exists without a Redis service; add it manually${NC}"
        return 0
    fi

    log "Adding Redis rate-limit override..."

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would create docker-compose.override.yml with Redis${NC}"
        return 0
    fi

    cat > "$override_file" <<'YAML'
# Added by deploy-updates.sh for shared rate-limit counters.
services:
  redis:
    # Valkey is the BSD-3-Clause fork of Redis 7.2 and is RESP-compatible.
    image: valkey/valkey:9.1.3-alpine
    container_name: ocr-valkey
    command: ["valkey-server", "--save", "", "--appendonly", "no"]
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "valkey-cli ping"]
      interval: 15s
      timeout: 5s
      retries: 10
      start_period: 10s

  backend:
    environment:
      RATELIMIT_STORAGE_URI: redis://redis:6379/0
    depends_on:
      redis:
        condition: service_healthy
YAML

    chmod 644 "$override_file"
    log "${GREEN}[ok] docker-compose.override.yml created with Redis${NC}"
}

# Put a memory ceiling on the long-lived services.
#
# The legacy root compose file is generated by install-platform.sh and then
# patched in place by later deploys, so it does not inherit the limits that
# platform/docker-compose.dev.yml carries. Without this a run-away query or a
# leaking worker takes the whole host down instead of one container.
#
# Both indentation styles appear in the wild: install-platform.sh writes
# services at column 0, while older checkouts use two spaces. Only keys at the
# services' own indent level are services; a nested "db:" under depends_on must
# not be mistaken for one.
_awk_helpers='
function ind(line,   n) { n = line; sub(/[^ ].*$/, "", n); return length(n) }
function ishdr(line) { return line ~ /^[ ]*[A-Za-z0-9_.-]+:[ ]*$/ }
function hdrname(line,   n) { n = line; sub(/^[ ]*/, "", n); sub(/:.*$/, "", n); return n }
'

compose_service_has_limit() {
    local file="$1" service="$2"
    awk -v svc="$service" "$_awk_helpers"'
        BEGIN { services_indent = -1; svc_indent = -1; in_services = 0
                in_target = 0; present = 0 }
        {
            if (!in_services) {
                if ($0 ~ /^[ ]*services:[ ]*$/) {
                    in_services = 1
                    services_indent = ind($0)
                }
                next
            }
            if (svc_indent < 0 && ishdr($0) && ind($0) > services_indent) {
                svc_indent = ind($0)
            }
            if (svc_indent >= 0 && ind($0) == svc_indent && ishdr($0)) {
                if (in_target) exit
                if (hdrname($0) == svc) { in_target = 1 }
                next
            }
            if (in_target && $0 ~ /^[ ]*mem_limit:/) { present = 1; exit }
        }
        END { exit(present ? 0 : 1) }
    ' "$file"
}

compose_add_limit() {
    local file="$1" service="$2" limit="$3"
    awk -v svc="$service" -v lim="$limit" "$_awk_helpers"'
        BEGIN { services_indent = -1; svc_indent = -1; in_services = 0; done = 0 }
        {
            if (!in_services) {
                if ($0 ~ /^[ ]*services:[ ]*$/) {
                    in_services = 1
                    services_indent = ind($0)
                }
                print
                next
            }
            if (svc_indent < 0 && ishdr($0) && ind($0) > services_indent) {
                svc_indent = ind($0)
            }
            print
            if (!done && svc_indent >= 0 && ind($0) == svc_indent && ishdr($0) \
                && hdrname($0) == svc) {
                printf "%*smem_limit: %s\n", svc_indent + 2, "", lim
                done = 1
            }
        }
    ' "$file" > "$file.memtmp" && mv "$file.memtmp" "$file"
}

compose_has_service() {
    local file="$1" service="$2"
    awk -v svc="$service" "$_awk_helpers"'
        BEGIN { services_indent = -1; svc_indent = -1; in_services = 0; found = 0 }
        {
            if (!in_services) {
                if ($0 ~ /^[ ]*services:[ ]*$/) {
                    in_services = 1
                    services_indent = ind($0)
                }
                next
            }
            if (svc_indent < 0 && ishdr($0) && ind($0) > services_indent) {
                svc_indent = ind($0)
            }
            if (svc_indent >= 0 && ind($0) == svc_indent && ishdr($0) \
                && hdrname($0) == svc) { found = 1; exit }
        }
        END { exit(found ? 0 : 1) }
    ' "$file"
}

patch_memory_limits_in() {
    local compose_file="$1"
    local pair service limit changed=0

    [ -f "$compose_file" ] || return 0

    for pair in \
        "db:${DB_MEM_LIMIT:-8g}" \
        "backend:${BACKEND_MEM_LIMIT:-2g}" \
        "frontend:${FRONTEND_MEM_LIMIT:-256m}" \
        "redis:${VALKEY_MEM_LIMIT:-512m}" \
        "valkey:${VALKEY_MEM_LIMIT:-512m}"; do
        service="${pair%%:*}"
        limit="${pair#*:}"

        if ! compose_has_service "$compose_file" "$service"; then
            continue
        fi
        if compose_service_has_limit "$compose_file" "$service"; then
            continue
        fi

        changed=$((changed + 1))
        if [ "$DRY_RUN" = true ]; then
            log "${YELLOW}[DRY RUN] Would set mem_limit $limit on $service in $(basename "$compose_file")${NC}"
            continue
        fi
        compose_add_limit "$compose_file" "$service" "$limit"
        log "${GREEN}[ok] mem_limit $limit on $service in $(basename "$compose_file")${NC}"
    done

    if [ "$changed" -eq 0 ]; then
        log "${GREEN}[ok] $(basename "$compose_file") already bounds every service${NC}"
    fi
}

patch_memory_limits() {
    # The rate-limit service lives in the override file on legacy installs, so
    # both files get the same treatment.
    patch_memory_limits_in "$PLATFORM_DIR/docker-compose.yml"
    if [ -f "$PLATFORM_DIR/docker-compose.override.yml" ]; then
        patch_memory_limits_in "$PLATFORM_DIR/docker-compose.override.yml"
    fi
}

# Build the namespaced wiki tree into the shared wiki_data volume.
# Uses the same one-shot wiki-builder as production. The builder reads
# Workbook/, Manual-Lite/, tools/wiki-gen/, mkdocs*.yml, and wikis.yaml from
# the repository, so it does not depend on a root mkdocs.yml.
seed_workbook() {
    log "${BLUE}Building all wikis...${NC}"

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would build all wikis${NC}"
        return 0
    fi

    cd "$PLATFORM_DIR"

    if ! grep -q "wiki_data" docker-compose.yml 2>/dev/null; then
        log "${YELLOW}[warn] wiki_data volume not found; skipping wiki build${NC}"
        return 0
    fi

    local compose_args=(-f docker-compose.yml)
    if [ -f docker-compose.override.yml ]; then
        compose_args+=(-f docker-compose.override.yml)
    fi

    # Legacy split installs predate the wiki-builder service. Add it through a
    # local override instead of rewriting the operator-managed compose file.
    if ! docker compose "${compose_args[@]}" --profile tools config --services 2>/dev/null | grep -qx wiki-builder; then
        log "Adding the one-shot wiki-builder service..."
        cat > docker-compose.wiki-builder.yml <<'YAML'
services:
  wiki-builder:
    build:
      context: ./platform/wiki-builder
      dockerfile: Dockerfile
    image: ocr-wiki-builder:latest
    profiles: ["tools"]
    volumes:
      - .:/repo:ro
      - wiki_data:/out
    environment:
      TZ: UTC
    restart: "no"
YAML
        compose_args+=(-f docker-compose.wiki-builder.yml)
    fi

    # Build before running. `compose run` reuses an existing image, so a builder
    # change would otherwise be published by the builder from the previous
    # release and look like a successful, silent no-op. Production rebuilds for
    # the same reason.
    log "Building the wiki-builder image..."
    if ! docker compose "${compose_args[@]}" --profile tools build wiki-builder 2>&1; then
        log "${YELLOW}[warn] wiki-builder image build failed; reusing the last image${NC}"
    fi

    log "Building all wikis (mkdocs build)..."
    if docker compose "${compose_args[@]}" --profile tools run --rm wiki-builder 2>&1; then
        log "${GREEN}[ok] All wikis built successfully${NC}"
    else
        log "${YELLOW}[warn] Wiki build had issues (some pages may still work)${NC}"
    fi
}

# Install/update the platform systemd service for auto-start on boot
install_systemd_service() {
    log "${BLUE}Installing/updating ocr-platform.service...${NC}"

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would install ocr-platform.service${NC}"
        return 0
    fi

    # A legacy dev deploy often runs without sudo. The platform is already up at
    # this point, so a non-writable unit directory must not fail the run (and
    # must not skip the state file).
    local systemd_dir="${OCR_SYSTEMD_DIR:-/etc/systemd/system}"
    if [ ! -d "$systemd_dir" ] || { [ ! -w "$systemd_dir" ] && [ "$(id -u)" -ne 0 ]; }; then
        log "${YELLOW}[warn] Cannot write ${systemd_dir} without root; skipping the unit. The running platform is unaffected.${NC}"
        return 0
    fi

    if ! cat > "${systemd_dir}/ocr-platform.service" << SVCEOF
[Unit]
Description=OpenCyberRange Docker Compose Platform
Documentation=https://github.com/RobChaykoski/opencyberrange
After=docker.service docker.socket
Requires=docker.service
Before=ocr-vpn-firewall.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=${PLATFORM_DIR}

ExecStartPre=/bin/bash -c 'for i in \$(seq 1 30); do docker info >/dev/null 2>&1 && exit 0; sleep 1; done; echo "Docker daemon not ready after 30s" >&2; exit 1'
ExecStart=/usr/bin/docker compose --project-directory ${PLATFORM_DIR} up -d --wait
ExecStop=/usr/bin/docker compose --project-directory ${PLATFORM_DIR} down

TimeoutStartSec=120
TimeoutStopSec=60

[Install]
WantedBy=multi-user.target
SVCEOF
    then
        log "${YELLOW}[warn] Could not write ocr-platform.service; continuing.${NC}"
        return 0
    fi

    systemctl daemon-reload 2>/dev/null || true
    systemctl enable ocr-platform.service 2>/dev/null || true
    log "${GREEN}[ok] ocr-platform.service installed and enabled${NC}"
}

# Rebuild and restart containers
rebuild_containers() {
    log "${BLUE}Rebuilding and restarting containers...${NC}"
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would run: docker compose build --no-cache backend frontend${NC}"
        log "${YELLOW}[DRY RUN] Would run: docker compose up -d${NC}"
        return 0
    fi
    
    cd "$PLATFORM_DIR"
    
    log "Building containers (this may take a while)..."
    if ! docker compose config -q; then
        error_exit "docker compose config failed after the update patches; refusing to build"
    fi
    if ! docker compose build --no-cache backend frontend; then
        error_exit "Docker build failed"
    fi
    
    log "Restarting services..."
    if ! docker compose up -d; then
        error_exit "Docker compose up failed"
    fi
    
    log "${GREEN}[ok] Containers rebuilt and restarted${NC}"

    # Re-apply VPN firewall rules (Docker restart can clobber iptables)
    if systemctl is-enabled ocr-vpn-firewall.service &>/dev/null; then
        systemctl restart ocr-vpn-firewall.service 2>/dev/null && \
            log "${GREEN}[ok] VPN firewall rules re-applied${NC}" || \
            log "${YELLOW}[warn] Could not restart VPN firewall service${NC}"
    fi
}

# Run database scripts (after containers are up)
run_database_scripts() {
    log "${BLUE}Running database scripts...${NC}"
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would run database scripts${NC}"
        return 0
    fi
    
    cd "$PLATFORM_DIR"
    
    # Run seed script if needed (check if tracks table is empty)
    if [ -f "$PLATFORM_DIR/backend/app/scripts/seed_curriculum.py" ]; then
        log "Checking if seed data is needed..."
        # Run seed script inside container
        docker compose exec -T backend python /app/scripts/seed_curriculum.py 2>/dev/null || \
        docker compose exec -T backend python /app/app/scripts/seed_curriculum.py 2>/dev/null || \
        log "${YELLOW}Note: Seed script may have already been run${NC}"
    fi
    
    # Seed the default learning-path achievements (idempotent; existing
    # operator-edited definitions are left untouched).
    if [ -f "$PLATFORM_DIR/backend/app/scripts/seed_achievements.py" ]; then
        log "Seeding default learning achievements..."
        docker compose exec -T backend python /app/app/scripts/seed_achievements.py || \
        docker compose exec -T backend python /app/scripts/seed_achievements.py || \
        log "${YELLOW}Note: Achievement seed may have already been run${NC}"
    fi

    # Run lab discovery script to update labs and flags from lab.yaml files
    log "Discovering labs and updating flags..."
    
    # Verify scripts exist on host (deployed by rsync in apply_platform_update)
    if [ ! -f "$PLATFORM_DIR/backend/app/scripts/discover_labs.py" ]; then
        log "${YELLOW}Warning: discover_labs.py not found at $PLATFORM_DIR/backend/app/scripts/discover_labs.py${NC}"
        return 0
    fi
    
    # Try multiple possible script locations
    local script_found=false
    local script_output=""
    
    # Check what's actually in the container for debugging
    log "Checking container structure..."
    docker compose exec -T backend ls -la /app/app/ 2>&1 | head -10 || true
    docker compose exec -T backend test -d /app/app/scripts && docker compose exec -T backend ls -la /app/app/scripts/ 2>&1 || true
    
    # Check if script exists in container (backend is mounted at /app, so backend/app/scripts -> /app/app/scripts)
    if docker compose exec -T backend test -f /app/app/scripts/discover_labs.py 2>/dev/null; then
        log "Found script at /app/app/scripts/discover_labs.py"
        script_output=$(docker compose exec -T backend python /app/app/scripts/discover_labs.py 2>&1)
        script_found=true
    elif docker compose exec -T backend test -f /app/scripts/discover_labs.py 2>/dev/null; then
        log "Found script at /app/scripts/discover_labs.py"
        script_output=$(docker compose exec -T backend python /app/scripts/discover_labs.py 2>&1)
        script_found=true
    else
        # Try copying directly into running container as fallback
        log "Script not found in container, copying directly..."
        docker compose cp "$PLATFORM_DIR/backend/app/scripts/discover_labs.py" backend:/tmp/discover_labs.py 2>/dev/null
        if docker compose exec -T backend test -f /tmp/discover_labs.py 2>/dev/null; then
            script_output=$(docker compose exec -T backend python /tmp/discover_labs.py 2>&1)
            script_found=true
        fi
    fi
    
    if [ "$script_found" = true ]; then
        # Show output if there is any
        if [ -n "$script_output" ]; then
            echo "$script_output"
        fi
        log "${GREEN}[ok] Lab discovery completed${NC}"
    else
        log "${YELLOW}Warning: discover_labs.py script not found in container${NC}"
        log "${YELLOW}  Host location: $PLATFORM_DIR/backend/app/scripts/discover_labs.py${NC}"
        log "${YELLOW}  Run manually: docker compose exec backend python /tmp/discover_labs.py${NC}"
        log "${YELLOW}  (after copying: docker compose cp $PLATFORM_DIR/backend/app/scripts/discover_labs.py backend:/tmp/)${NC}"
    fi

}

# Pre-build lab Docker images so student spawns are instant
prebuild_lab_images() {
    log "${BLUE}Pre-building lab Docker images...${NC}"

    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would run: prebuild-labs.sh${NC}"
        return 0
    fi

    local prebuild_script="$REPO_DIR/scripts/prebuild-labs.sh"
    if [ -f "$prebuild_script" ]; then
        chmod +x "$prebuild_script"
        # Run prebuild - don't fail deployment if some labs fail to build
        if bash "$prebuild_script"; then
            log "${GREEN}[ok] All lab images pre-built successfully${NC}"
        else
            log "${YELLOW}[warn] Some lab images failed to build (see logs above)${NC}"
            log "${YELLOW}  Students may experience slower spawns for those labs${NC}"
        fi
    else
        log "${YELLOW}[warn] prebuild-labs.sh not found, skipping image pre-build${NC}"
    fi
}

# Verify deployment
verify_deployment() {
    log "${BLUE}Verifying deployment...${NC}"
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}[DRY RUN] Would verify deployment${NC}"
        return 0
    fi
    
    cd "$PLATFORM_DIR"
    
    # Check if containers are running
    if ! docker compose ps | grep -q "Up"; then
        log "${YELLOW}Warning: Some containers may not be running${NC}"
    else
        log "${GREEN}[ok] Containers are running${NC}"
    fi
    
    # Quick change-table, dimension, metadata, and ledger-chain gate. The full
    # row-hash verification stays in the daily host job; this catches a missing
    # trigger, a broken prev_hash link, or a curriculum dimension that vanished
    # during the update.
    if docker compose cp "$REPO_DIR/scripts/database_integrity.py" backend:/tmp/database_integrity.py 2>/dev/null; then
        if docker compose exec -T -w /app -e PYTHONPATH=/app backend python /tmp/database_integrity.py --dimensions; then
            log "${GREEN}[ok] Dimensions, change tables, and ledger chain passed${NC}"
        else
            log "${RED}[fail] Dimensions or change-table validation failed${NC}"
            return 1
        fi
    else
        log "${YELLOW}[warn] Could not copy database_integrity.py for the dimension check${NC}"
    fi
}

# Update state file
update_state() {
    local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    
    if [ "$DRY_RUN" = true ]; then
        return 0
    fi
    
    # Create directory if it doesn't exist and ensure proper permissions
    local state_dir=$(dirname "$STATE_FILE")
    if [ ! -d "$state_dir" ]; then
        mkdir -p "$state_dir" 2>/dev/null || {
            log "${YELLOW}Warning: Could not create state file directory${NC}"
            return 0
        }
    fi
    
    # Try to write state file, but don't fail if we can't
    local verified_ref_json="null"
    local verified_sha_json="null"
    if [ -n "$VERIFIED_RELEASE_REF" ]; then
        verified_ref_json="\"$VERIFIED_RELEASE_REF\""
    fi
    if [ -n "$VERIFIED_RELEASE_SHA" ]; then
        verified_sha_json="\"$VERIFIED_RELEASE_SHA\""
    fi
    if cat > "$STATE_FILE" << EOF 2>/dev/null; then
{
    "last_deployment": "$timestamp",
    "platform_applied": $DEPLOY_PLATFORM,
    "backup_path": "$BACKUP_DIR",
    "verified_ref": $verified_ref_json,
    "verified_sha": $verified_sha_json
}
EOF
        log "${GREEN}[ok] State file updated${NC}"
    else
        log "${YELLOW}Note: Could not write state file (permission issue)${NC}"
    fi
}

# Main execution
main() {
    echo ""
    echo -e "${RED}${BOLD}     ██████╗  ██████╗██████╗ ${NC}"
    echo -e "${RED}${BOLD}    ██╔═══██╗██╔════╝██╔══██╗${NC}"
    echo -e "${YELLOW}${BOLD}    ██║   ██║██║     ██████╔╝${NC}"
    echo -e "${GREEN}${BOLD}    ██║   ██║██║     ██╔══██╗${NC}"
    echo -e "${CYAN}${BOLD}    ╚██████╔╝╚██████╗██║  ██║${NC}"
    echo -e "${BLUE}${BOLD}     ╚═════╝  ╚═════╝╚═╝  ╚═╝${NC}"
    echo ""
    echo -e "${BOLD}${MAGENTA}    ╔═══════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${MAGENTA}    ║${NC}${BOLD}   O p e n C y b e r R a n g e         ${MAGENTA}║${NC}"
    echo -e "${BOLD}${MAGENTA}    ║${NC}${DIM}   Update Deployment                  ${MAGENTA}${BOLD}║${NC}"
    echo -e "${BOLD}${MAGENTA}    ╚═══════════════════════════════════════╝${NC}"
    echo ""
    log ""
    
    if [ "$LIST_BACKUPS" = true ]; then
        list_backups
        return 0
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log "${YELLOW}DRY RUN MODE - No changes will be made${NC}"
        log ""
    fi
    
    preflight_checks
    log ""
    
    check_active_sessions
    log ""
    
    local backup_path=$(create_backup)
    log ""
    
    git_pull
    log ""

    verify_supply_chain
    log ""

    if [ "$DEPLOY_PLATFORM" = true ]; then
        apply_platform_update
        log ""
    fi

    if [ "$DEPLOY_PLATFORM" = true ]; then
        patch_docker_compose
        log ""
        patch_workbook_volumes
        log ""
        patch_wiki_courses_volume
        log ""
        patch_redis_service
        log ""
        patch_memory_limits
        log ""
        rebuild_containers
        log ""
        run_database_scripts
        log ""
        seed_workbook
        log ""
        if [ "$PREBUILD_IMAGES" = true ]; then
            prebuild_lab_images
            log ""
        else
            log "${DIM}Skipping lab-image pre-build (labs build on first spawn). Pass --prebuild to build all now.${NC}"
            log ""
        fi
        verify_deployment
        log ""
        if [ "$CANARY" = true ]; then
            run_canary
            log ""
        fi
        install_systemd_service
        log ""
    fi

    update_state
    
    log "${GREEN}========================================${NC}"
    log "${GREEN}Deployment completed successfully!${NC}"
    log "${GREEN}========================================${NC}"
    log ""
    log "Backup location: $backup_path"
    log "Log file: $LOG_FILE"
    log "State file: $STATE_FILE"
}

# Run main function
main "$@"

