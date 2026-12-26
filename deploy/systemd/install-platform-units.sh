#!/usr/bin/env bash
# Install the OpenCyberRange boot units and the platform watchdog.
#
# This is the host-side half of the boot fix. It commits nothing and touches
# no application data. Run it with sudo on each application host after the
# release checkout is present.
#
# Usage:
#   sudo bash deploy/systemd/install-platform-units.sh \
#       --platform-dir /home/ocr/opencyberrange
#
#   bash deploy/systemd/install-platform-units.sh --dry-run
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLATFORM_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
DRY_RUN=0

while [ $# -gt 0 ]; do
  case "$1" in
    --platform-dir) PLATFORM_DIR="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help)
      sed -n '2,16p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

PLATFORM_DIR="$(cd "$PLATFORM_DIR" && pwd)"
if [ ! -f "$PLATFORM_DIR/scripts/ensure-platform.sh" ]; then
  echo "not an OpenCyberRange checkout: $PLATFORM_DIR" >&2
  exit 1
fi

render() {
  sed "s|@PLATFORM_DIR@|$PLATFORM_DIR|g" "$1"
}

install_unit() {
  local source="$1" target="$2"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "--- $target"
    render "$source"
    return
  fi
  install -m 0644 /dev/stdin "$target" < <(render "$source")
}

if [ "$DRY_RUN" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
  echo "run with sudo (or pass --dry-run)" >&2
  exit 1
fi

if [ "$DRY_RUN" -eq 1 ]; then
  echo "dry run: platform dir $PLATFORM_DIR"
else
  echo "installing boot units for $PLATFORM_DIR"
fi

install_unit "$SCRIPT_DIR/ocr-platform.service" /etc/systemd/system/ocr-platform.service
install_unit "$SCRIPT_DIR/ocr-platform-watchdog.service" /etc/systemd/system/ocr-platform-watchdog.service
install_unit "$SCRIPT_DIR/ocr-platform-watchdog.timer" /etc/systemd/system/ocr-platform-watchdog.timer

if [ "$DRY_RUN" -eq 0 ]; then
  install -d -m 0755 /etc/systemd/system/containerd.service.d
  install -m 0644 "$SCRIPT_DIR/containerd-timeout.conf" \
    /etc/systemd/system/containerd.service.d/timeout.conf
  # The older add-on unit has a hard Requires=docker.service and is superseded
  # by the watchdog. Disable it so a cold boot has one recovery path.
  if systemctl is-enabled --quiet ocr-compose-up.service 2>/dev/null; then
    systemctl disable --now ocr-compose-up.service || true
  fi
  systemctl daemon-reload
  systemctl enable --now ocr-platform-watchdog.timer
  # enable --now leaves an already-active timer on its old schedule. Restart it
  # so a changed OnCalendar replaces an elapsed OnBootSec/OnUnitActiveSec timer.
  systemctl restart ocr-platform-watchdog.timer
  systemctl start ocr-platform.service
  echo
  systemctl --no-pager status ocr-platform.service ocr-platform-watchdog.timer | sed -n '1,40p'
fi
