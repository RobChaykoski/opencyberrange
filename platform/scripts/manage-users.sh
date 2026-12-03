#!/bin/bash
# OpenCyberRange - user management menu.
#
# This is a thin wrapper. Every operation runs inside the backend container
# through `app.scripts.manage_users`, so it uses the application's Argon2id
# hasher, password policy, session revocation, and security-event audit.
#
# Nothing here writes a password to a log file. Generated passwords are printed
# once, to the terminal.
#
# Usage:
#   bash manage-users.sh                 # interactive menu
#   bash manage-users.sh list            # pass-through to the CLI
#   bash manage-users.sh reset-password alice --generate

set -Eeuo pipefail

PLATFORM_DIR="${PLATFORM_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"

if ! command -v docker >/dev/null 2>&1; then
    echo "ERROR: docker is not installed or not on PATH." >&2
    exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
    echo "ERROR: docker compose v2 is not available." >&2
    exit 1
fi

COMPOSE=()
ENV_ARGS=()
if [[ -f "$PLATFORM_DIR/.env" ]]; then
    ENV_ARGS=(--env-file "$PLATFORM_DIR/.env")
fi
for file in docker-compose.yml docker-compose.prod.yml docker-compose.override.yml docker-compose.adopt.yml; do
    if [[ -f "$PLATFORM_DIR/$file" ]]; then
        COMPOSE+=(-f "$PLATFORM_DIR/$file")
    fi
done
if [[ ${#COMPOSE[@]} -eq 0 ]]; then
    echo "ERROR: no docker-compose file found in $PLATFORM_DIR." >&2
    exit 1
fi

# The container has no USER/LOGNAME; pass the host operator for the audit row.
OPERATOR="${SUDO_USER:-${USER:-}}"
OPERATOR_ARGS=()
if [[ -n "$OPERATOR" ]]; then
    OPERATOR_ARGS=(-e "OC_OPERATOR=$OPERATOR")
fi

run_cli() {
    local tty=()
    # A password prompt needs a TTY. For scripted calls keep stdin clean.
    if [[ ! -t 0 ]]; then
        tty=(-T)
    fi
    docker compose "${ENV_ARGS[@]}" "${COMPOSE[@]}" exec "${tty[@]}" \
        "${OPERATOR_ARGS[@]}" backend python -m app.scripts.manage_users "$@"
}

# Pass-through mode: the menu is only the default when no arguments are given.
if [[ $# -gt 0 ]]; then
    exec docker compose "${ENV_ARGS[@]}" "${COMPOSE[@]}" exec -T \
        "${OPERATOR_ARGS[@]}" backend python -m app.scripts.manage_users "$@"
fi

menu() {
    cat <<'EOF'

==========================================
  OpenCyberRange - User Management
==========================================
  1) List accounts
  2) Reset a password
  3) Change a role
  4) Disable an account
  5) Enable an account
  6) Unlock an account
  q) Quit
EOF
}

while true; do
    menu
    read -r -p "Choose an option: " choice || exit 0
    case "$choice" in
        1)
            run_cli list
            ;;
        2)
            read -r -p "Username: " username
            [[ -n "$username" ]] || { echo "A username is required." >&2; continue; }
            read -r -p "Generate a temporary password? [Y/n]: " generate
            if [[ "$generate" =~ ^[nN]$ ]]; then
                run_cli reset-password "$username"
            else
                run_cli reset-password "$username" --generate
            fi
            ;;
        3)
            read -r -p "Username: " username
            read -r -p "New role (student|instructor|admin): " role
            [[ -n "$username" && -n "$role" ]] || { echo "Username and role are required." >&2; continue; }
            run_cli set-role "$username" "$role"
            ;;
        4)
            read -r -p "Username to disable: " username
            [[ -n "$username" ]] || { echo "A username is required." >&2; continue; }
            run_cli disable "$username"
            ;;
        5)
            read -r -p "Username to enable: " username
            [[ -n "$username" ]] || { echo "A username is required." >&2; continue; }
            run_cli enable "$username"
            ;;
        6)
            read -r -p "Username to unlock: " username
            [[ -n "$username" ]] || { echo "A username is required." >&2; continue; }
            run_cli unlock "$username"
            ;;
        q|Q)
            exit 0
            ;;
        *)
            echo "Unknown option." >&2
            ;;
    esac
done
