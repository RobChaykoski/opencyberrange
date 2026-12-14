#!/bin/bash
# ==============================================================================
# OpenCyberRange — Pre-build Lab Docker Images
# ==============================================================================
#
# Builds all lab Docker images ahead of time so student spawns are instant.
# Without pre-building, the first spawn triggers a full Docker build which
# can take minutes and hit the 120s timeout.
#
# USAGE:
#   ./scripts/prebuild-labs.sh                    # Build all labs
#   ./scripts/prebuild-labs.sh --track Windows    # Build one track
#   ./scripts/prebuild-labs.sh --lab windows-1-1-basic-port-scan  # Build one lab
#   ./scripts/prebuild-labs.sh --dry-run          # Show what would be built
#   ./scripts/prebuild-labs.sh --parallel 4       # Build 4 labs at a time
#
# ==============================================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
# Lab definitions live under platform/labs; keep the top-level fallback for
# older checkouts.
if [ -d "$PROJECT_ROOT/platform/labs" ]; then
    LABS_DIR="$PROJECT_ROOT/platform/labs"
else
    LABS_DIR="$PROJECT_ROOT/labs"
fi
LOG_DIR="$PROJECT_ROOT/scripts/.build-logs"

# Defaults
FILTER_TRACK=""
FILTER_LAB=""
DRY_RUN=false
PARALLEL=1
FORCE=false
CHANGED_ONLY=true
MANIFEST_FILE="$PROJECT_ROOT/scripts/.lab-build-manifest.json"
HASH_HELPER="$SCRIPT_DIR/lab_build_hash.py"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --track)
            FILTER_TRACK="$2"
            shift 2
            ;;
        --lab)
            FILTER_LAB="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --parallel)
            PARALLEL="$2"
            shift 2
            ;;
        --force)
            FORCE=true
            shift
            ;;
        --changed)
            CHANGED_ONLY=true
            shift
            ;;
        --all)
            CHANGED_ONLY=false
            shift
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Pre-build Docker images for all labs so student spawns are instant."
            echo ""
            echo "Options:"
            echo "  --track TRACK    Only build labs in this track directory (e.g., Windows, Web)"
            echo "  --lab SLUG       Only build a specific lab by slug"
            echo "  --changed        Build only new or changed labs (default)"
            echo "  --all            Rebuild every selected lab, even if unchanged"
            echo "  --parallel N     Build N labs concurrently (default: 1)"
            echo "  --force          Force rebuild even if image exists (--no-cache)"
            echo "  --dry-run        Show what would be built without building"
            echo "  -h, --help       Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Verify Docker is available
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed or not in PATH${NC}"
    exit 1
fi

if ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not available${NC}"
    exit 1
fi

# Serialise manual and deploy-started builds. A second run exits instead of
# competing for the same image tags and disk. The deploy script relies on this
# lock rather than wrapping the call, so a manual `--all` is protected too.
if [ "$DRY_RUN" = false ] && command -v flock >/dev/null 2>&1; then
    # A lock left behind by a root-run deploy is root-owned, so a learner or
    # instructor running this by hand cannot open it. Probe in a subshell, then
    # open the chosen file in THIS shell: a probe that runs in a subshell closes
    # its descriptor on exit and leaves flock with a bad file descriptor.
    if ( exec 9>/tmp/ocr-lab-prebuild.lock ) 2>/dev/null; then
        exec 9>/tmp/ocr-lab-prebuild.lock
    else
        exec 9>"${TMPDIR:-/tmp}/ocr-lab-prebuild.$(id -u).lock" || {
            echo "Cannot create a prebuild lock; refusing to run unguarded."
            exit 1
        }
    fi
    flock -n 9
    lock_rc=$?
    if [ "$lock_rc" -eq 1 ]; then
        echo "Another lab prebuild is running; exiting."
        exit 0
    elif [ "$lock_rc" -ne 0 ]; then
        echo "Could not lock the prebuild lock file; refusing to run unguarded."
        exit 1
    fi
fi

# The reviewed topology node image backs every x-ocr-topology lab. Build it
# once, before the lab loop, so a topology spawn never builds on demand.
if [ "$DRY_RUN" = false ] && [ -d "$PROJECT_ROOT/platform/topology-node" ]; then
    echo -e "${CYAN}Building reviewed topology node image...${NC}"
    if ! docker build -t ocr-lab/topology-node:latest "$PROJECT_ROOT/platform/topology-node"; then
        echo -e "${RED}Error: could not build ocr-lab/topology-node:latest${NC}"
        exit 1
    fi
fi

# --- Disk headroom -----------------------------------------------------------
# A full prebuild writes tens of GB of images + build cache. When the docker
# filesystem fills mid-run, image-layer and apt writes truncate, and apt then
# fails with the deeply misleading "At least one invalid signature was
# encountered" -- which looks like a network/GPG bug, not "no space left". So
# guard on free space up front AND before every build, and report it plainly.
DOCKER_ROOT="$(docker info -f '{{.DockerRootDir}}' 2>/dev/null || echo /var/lib/docker)"
CRITICAL_FREE_GB="${OCR_PREBUILD_MIN_FREE_GB:-10}"     # abort below this
RECOMMEND_FREE_GB="${OCR_PREBUILD_RECOMMEND_GB:-60}"   # warn below this
avail_gb() { df -BG --output=avail "$DOCKER_ROOT" 2>/dev/null | tail -1 | tr -dc '0-9'; }

# Create log directory
mkdir -p "$LOG_DIR"

# Refuse to build from lab sources that have drifted from the reviewed lock.
if [ -f "$PROJECT_ROOT/supply-chain.lock.json" ] && [ "${ALLOW_LAB_DRIFT:-0}" != "1" ]; then
    echo "[*] Verifying lab source against supply-chain.lock.json"
    if ! python3 "$PROJECT_ROOT/scripts/supply_chain.py" --check --labs-only; then
        echo "ERROR: lab source has drifted from the reviewed supply-chain lock." >&2
        echo "Review the change, then run: python3 scripts/supply_chain.py --update" >&2
        echo "To build an intentional working tree, set ALLOW_LAB_DRIFT=1." >&2
        exit 1
    fi
fi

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
echo -e "${BOLD}${MAGENTA}    ║${NC}${DIM}   Pre-build Lab Images               ${MAGENTA}${BOLD}║${NC}"
echo -e "${BOLD}${MAGENTA}    ╚═══════════════════════════════════════╝${NC}"
echo ""

if [ "$DRY_RUN" = true ]; then
    echo -e "${YELLOW}DRY RUN MODE - No images will be built${NC}"
    echo ""
fi

# --- Incremental build manifest ---------------------------------------------
# A lab is rebuilt when its content hash (lab dir + every build context) or
# service list changes, or when a stable image tag is missing. The manifest is
# generated state and is not committed.
lab_meta() {
    python3 "$HASH_HELPER" "$1"
}

manifest_hash() {
    [ -f "$MANIFEST_FILE" ] || { echo ""; return 0; }
    python3 - "$MANIFEST_FILE" "$1" <<'PY'
import json, sys
try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("")
    raise SystemExit
entry = (data.get("labs") or {}).get(sys.argv[2]) or {}
print(entry.get("hash", ""))
PY
}

images_present() {
    local slug="$1"; shift
    [ "$#" -gt 0 ] || return 0
    local svc
    for svc in "$@"; do
        docker image inspect "ocr-lab/${slug}-${svc}:latest" >/dev/null 2>&1 || return 1
    done
    return 0
}

manifest_record() {
    local slug="$1" hash="$2" services="$3"
    mkdir -p "$(dirname "$MANIFEST_FILE")"
    python3 - "$MANIFEST_FILE" "$slug" "$hash" "$services" <<'PY'
import datetime, json, sys
path, slug, digest, services = sys.argv[1:5]
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception:
    data = {"version": 1, "labs": {}}
data.setdefault("labs", {})[slug] = {
    "hash": digest,
    "services": services.split(),
    "built_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
}
with open(path, "w", encoding="utf-8") as handle:
    json.dump(data, handle, indent=2, sort_keys=True)
    handle.write("\n")
PY
}

# Collect labs to build
declare -a LABS_TO_BUILD=()
SKIPPED=0

for track_dir in "$LABS_DIR"/*/; do
    track_name=$(basename "$track_dir")

    # Skip hidden directories
    [[ "$track_name" == .* ]] && continue

    # Filter by track if specified
    if [ -n "$FILTER_TRACK" ] && [ "$track_name" != "$FILTER_TRACK" ]; then
        continue
    fi

    for lab_dir in "$track_dir"*/; do
        lab_slug=$(basename "$lab_dir")

        # Skip hidden directories
        [[ "$lab_slug" == .* ]] && continue

        # Filter by specific lab if specified
        if [ -n "$FILTER_LAB" ] && [ "$lab_slug" != "$FILTER_LAB" ]; then
            continue
        fi

        # Must have docker-compose.yml
        if [ ! -f "$lab_dir/docker-compose.yml" ]; then
            continue
        fi

        local_meta=$(lab_meta "$lab_dir")
        lab_hash=$(printf '%s' "$local_meta" | python3 -c 'import json,sys; print(json.load(sys.stdin)["hash"])')
        lab_services=$(printf '%s' "$local_meta" | python3 -c 'import json,sys; print(" ".join(json.load(sys.stdin)["services"]))')

        if [ "$CHANGED_ONLY" = true ] && [ "$FORCE" != true ]; then
            stored_hash=$(manifest_hash "$lab_slug")
            if [ -n "$lab_hash" ] && [ "$stored_hash" = "$lab_hash" ] && images_present "$lab_slug" $lab_services; then
                SKIPPED=$((SKIPPED + 1))
                continue
            fi
        fi

        LABS_TO_BUILD+=("$track_name|$lab_slug|$lab_dir|$lab_hash|$lab_services")
    done
done

TOTAL=${#LABS_TO_BUILD[@]}

if [ "$TOTAL" -eq 0 ]; then
    echo -e "${YELLOW}No labs found to build.${NC}"
    if [ -n "$FILTER_TRACK" ]; then
        echo "  Track filter: $FILTER_TRACK"
    fi
    if [ -n "$FILTER_LAB" ]; then
        echo "  Lab filter: $FILTER_LAB"
    fi
    exit 0
fi

echo -e "Found ${GREEN}$TOTAL${NC} labs to build"
if [ "$SKIPPED" -gt 0 ]; then
    echo -e "Skipped ${GREEN}$SKIPPED${NC} unchanged lab(s) with current images"
fi
echo ""

# --- Order by curriculum so a backgrounded prebuild readies the labs students
#     hit first, first: Level 1 of every track, then Level 2, ... capstones last.
_lab_level() {
    case "$1" in
        *final*|*capstone*) echo 900 ;;
        *midterm*|*exam*)   echo 800 ;;
        *) local l; l=$(printf '%s' "$1" | grep -oE '\-[0-9]+\-' | head -1 | tr -d '-'); echo "${l:-500}" ;;
    esac
}
if [ "$DRY_RUN" != true ] && [ -z "$FILTER_LAB" ] && [ "$TOTAL" -gt 1 ]; then
    _keyed=()
    for _e in "${LABS_TO_BUILD[@]}"; do
        IFS='|' read -r _t _s _d <<< "$_e"
        _keyed+=("$(printf '%03d' "$(_lab_level "$_s")")|$_e")
    done
    IFS=$'\n' _sorted=($(printf '%s\n' "${_keyed[@]}" | sort)); unset IFS
    LABS_TO_BUILD=()
    for _e in "${_sorted[@]}"; do LABS_TO_BUILD+=("${_e#*|}"); done
fi

# --- Progress file the backend reads (/labs/.prebuild-progress.json) to show a
#     "still preparing" banner and gate spawns of not-yet-built labs. ---
PROGRESS_FILE="$LABS_DIR/.prebuild-progress.json"
_done_slugs=(); _failed_slugs=()
_json_array() { if [ "$#" -eq 0 ]; then echo "[]"; else local o; o=$(printf '"%s",' "$@"); echo "[${o%,}]"; fi; }
write_progress() {
    [ "$DRY_RUN" = true ] && return 0
    printf '{"total":%d,"done_count":%d,"done":%s,"failed":%s,"building":"%s","complete":%s}\n' \
        "$TOTAL" "${#_done_slugs[@]}" "$(_json_array "${_done_slugs[@]}")" \
        "$(_json_array "${_failed_slugs[@]}")" "${1:-}" "${2:-false}" \
        > "$PROGRESS_FILE" 2>/dev/null || true
}

write_progress "" false

# --- Disk preflight: fail fast with a plain message, not 60 cryptic GPG errors
if [ "$DRY_RUN" != true ]; then
    FREE_NOW=$(avail_gb)
    if [ -n "$FREE_NOW" ]; then
        echo -e "Disk: ${FREE_NOW}G free on ${DOCKER_ROOT}"
        if [ "$FREE_NOW" -lt "$CRITICAL_FREE_GB" ]; then
            echo -e "${RED}${BOLD}Not enough disk to build.${NC} Only ${FREE_NOW}G free on ${DOCKER_ROOT}"
            echo -e "${RED}(floor ${CRITICAL_FREE_GB}G). A full prebuild needs tens of GB; on a full disk"
            echo -e "the builds corrupt and apt fails with a misleading \"invalid signature\" error.${NC}"
            echo -e "${YELLOW}Free space (docker builder prune -af) or grow the disk, then re-run.${NC}"
            exit 1
        fi
        if [ "$FREE_NOW" -lt "$RECOMMEND_FREE_GB" ]; then
            echo -e "${YELLOW}WARNING: ${FREE_NOW}G free is below the recommended ${RECOMMEND_FREE_GB}G for a"
            echo -e "full prebuild. It may run out partway; watch for a disk-space stop below.${NC}"
        fi
        echo ""
    fi
fi

# Build function for a single lab
build_lab() {
    local track_name="$1"
    local lab_slug="$2"
    local lab_dir="$3"
    local index="$4"
    local total="$5"
    local lab_hash="$6"
    local lab_services="$7"
    local log_file="$LOG_DIR/${lab_slug}.log"

    if [ "$DRY_RUN" = true ]; then
        echo -e "  [${index}/${total}] ${BLUE}Would build:${NC} ${track_name}/${lab_slug}"
        return 0
    fi

    echo -e "  [${index}/${total}] ${BLUE}Building:${NC} ${track_name}/${lab_slug}..."

    local build_args=("docker" "compose" "-f" "$lab_dir/docker-compose.yml" "-p" "prebuild-${lab_slug}" "build")

    if [ "$FORCE" = true ]; then
        build_args+=("--no-cache")
    fi

    if "${build_args[@]}" > "$log_file" 2>&1; then
        # Publish stable tags the backend can use directly, without per-user
        # retagging. The hash tag keeps an immutable record of what was built.
        local svc img_id
        for svc in $lab_services; do
            img_id=""
            for candidate in "prebuild-${lab_slug}-${svc}:latest" "${lab_slug}-${svc}:latest"; do
                img_id=$(docker image inspect "$candidate" --format '{{.Id}}' 2>/dev/null || true)
                [ -n "$img_id" ] && break
            done
            if [ -z "$img_id" ]; then
                echo -e "  [${index}/${total}] ${RED}FAILED${NC} ${track_name}/${lab_slug} (no image for service ${svc})"
                echo -e "           ${YELLOW}Log: $log_file${NC}"
                return 1
            fi
            docker tag "$img_id" "ocr-lab/${lab_slug}-${svc}:latest" >/dev/null 2>&1 || true
            [ -n "$lab_hash" ] && docker tag "$img_id" "ocr-lab/${lab_slug}-${svc}:${lab_hash}" >/dev/null 2>&1 || true
        done
        manifest_record "$lab_slug" "$lab_hash" "$lab_services"
        echo -e "  [${index}/${total}] ${GREEN}OK${NC}     ${track_name}/${lab_slug}"
        return 0
    else
        echo -e "  [${index}/${total}] ${RED}FAILED${NC} ${track_name}/${lab_slug}"
        echo -e "           ${YELLOW}Log: $log_file${NC}"
        return 1
    fi
}

# Build labs
SUCCESS=0
FAILED=0
FAILED_LABS=()

DISK_ABORT=false
for i in "${!LABS_TO_BUILD[@]}"; do
    IFS='|' read -r track_name lab_slug lab_dir lab_hash lab_services <<< "${LABS_TO_BUILD[$i]}"
    index=$((i + 1))

    # Stop BEFORE the disk fills. A truncated image/apt write does not just fail
    # the current lab -- it corrupts silently and surfaces as apt "invalid
    # signature" on every following build. A clean stop with a real reason beats
    # dozens of red herrings.
    if [ "$DRY_RUN" != true ]; then
        FREE_NOW=$(avail_gb)
        if [ -n "$FREE_NOW" ] && [ "$FREE_NOW" -lt "$CRITICAL_FREE_GB" ]; then
            echo ""
            echo -e "${RED}${BOLD}Out of disk: ${FREE_NOW}G free on ${DOCKER_ROOT} (floor ${CRITICAL_FREE_GB}G).${NC}"
            echo -e "${YELLOW}Stopped after ${SUCCESS}/${TOTAL} built to avoid corrupt images and the"
            echo -e "misleading apt \"invalid signature\" cascade a full disk causes. Reclaim space"
            echo -e "(docker builder prune -af) or grow the disk, then re-run to finish the rest.${NC}"
            DISK_ABORT=true
            break
        fi
    fi

    write_progress "$lab_slug" false
    if build_lab "$track_name" "$lab_slug" "$lab_dir" "$index" "$TOTAL" "$lab_hash" "$lab_services"; then
        SUCCESS=$((SUCCESS + 1))
        _done_slugs+=("$lab_slug"); write_progress "" false
    else
        FAILED=$((FAILED + 1))
        FAILED_LABS+=("$track_name/$lab_slug")
        _failed_slugs+=("$lab_slug"); write_progress "" false
    fi
done
# Mark the run complete (whether all built or a disk-abort stopped it) so the
# backend stops gating spawns / showing the banner for what did build.
write_progress "" true

# Summary
echo ""
echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}  Build Summary${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

if [ "$DRY_RUN" = true ]; then
    echo -e "  Would build: ${TOTAL} labs"
    [ "$SKIPPED" -gt 0 ] && echo -e "  Up to date: ${SKIPPED} labs"
else
    echo -e "  Total:   ${TOTAL}"
    echo -e "  ${GREEN}Success: ${SUCCESS}${NC}"
    [ "$SKIPPED" -gt 0 ] && echo -e "  Up to date: ${SKIPPED}"
    if [ "$FAILED" -gt 0 ]; then
        echo -e "  ${RED}Failed:  ${FAILED}${NC}"
        echo ""
        echo -e "  ${RED}Failed labs:${NC}"
        for lab in "${FAILED_LABS[@]}"; do
            echo -e "    - $lab"
        done
        echo ""
        echo -e "  Build logs: $LOG_DIR/"
    fi
fi

echo ""

# Reclaim the BuildKit cache: once the images exist the cache is pure overhead
# and is the main reason the prebuild footprint balloons far past the image
# sizes. Pruning it here keeps the persistent footprint to just the images.
if [ "$DRY_RUN" != true ]; then
    echo -e "Reclaiming build cache (keeps the on-disk footprint to the images only)..."
    docker builder prune -f >/dev/null 2>&1 || true
    LEFT=$(avail_gb); [ -n "$LEFT" ] && echo -e "  ${LEFT}G free on ${DOCKER_ROOT} after prune."
    echo ""
fi

# Exit non-zero if any build failed OR we stopped on disk, so the installer warns.
if [ "$FAILED" -gt 0 ] || [ "$DISK_ABORT" = true ]; then
    exit 1
fi
