# RangeBox security model

RangeBox is a disposable Kali/Ubuntu/REMnux desktop for training. The learner is
intentionally the administrator **inside** the container; the isolation boundary
is the container network and the host firewall, not the Linux user inside the
desktop.

## Accepted design

- The desktop user (`kali`/`student`) has passwordless sudo because the exercises
  install tools, edit system files, and practise privilege escalation. Removing
  sudo would break the teaching contract.
- Firefox runs with `MOZ_DISABLE_CONTENT_SANDBOX=1`. The desktop is an isolated
  X server inside a container without the user-namespace support needed for the
  browser sandbox. The compensating control is that the browser has no host
  filesystem, no host network, and the container is destroyed after the session.
  Docker's default seccomp profile blocks `clone(CLONE_NEWUSER)`, so enabling the
  sandbox would mean granting user namespaces to a container where the learner
  is already root; that widens the kernel attack surface for no gain, because
  the browser has nothing on the host to protect. Firefox therefore shows a
  "security sandbox is disabled" infobar on every window. The image ships a
  seeded profile whose `chrome/userChrome.css` hides that infobar, and
  `firefox/user.js` records the prefs behind that decision. The bar is hidden,
  not fixed: this is a deliberate, documented trade-off.
- The container is not privileged, does not use host networking, and has no
  access to the Docker socket. Lab networks are separate bridges with host
  firewall rules applied by the installer/Peer Manager.

## Browser-desktop transport

The Kali RangeBox image runs KasmVNC (Xvnc plus its built-in web server) on
port 6080. The platform never loads the browser client from the container: a
student is root inside the container and could modify it. Instead, the platform
serves a pinned, unmodified KasmVNC client from `/kasm/` and proxies only the
WebSocket to the container. The proxy authenticates a short-lived ticket,
checks session ownership, and drops input for admin view-only sessions.

KasmVNC runs with `SecurityTypes None` and `DisableBasicAuth` because the port
is only reachable on the internal Docker network and the platform proxy is the
authentication boundary. KasmVNC's HTTPS listener is disabled; the platform
terminates TLS.

## Boundary

The learner may be root inside RangeBox, but must not be able to:

- reach the host management interface or the Docker socket;
- reach another learner's network;
- persist data after the session is stopped;
- reach the public internet unless the lab explicitly needs it.

Host firewall/routing rules and the isolation audit
(`scripts/audit-lab-isolation.py`) are the enforcement points. Re-verify them
after any firewall, Docker, or VPN change.

## Data

RangeBox holds no learner records, credentials to the platform, or persistent
personal data. The platform account, workbook, and flag delivery live outside
the desktop container. Treat anything typed into a lab as disposable.

## Egress policy

Lab and RangeBox containers may reach their own and other lab subnets at the
host firewall, but Docker bridge isolation still blocks cross-lab containers.
The shared target network (`10.150.0.0/24`) and the QEMU guest network
(`172.30.0.0/16`, management ports dropped) are allowed. Everything else is
dropped: the host LAN and published platform ports (`172.16.0.0/12`), lab
gateways (`.254`), the internet, and link-local/cloud metadata.

The rules live in `DOCKER-USER` plus a dedicated `OCR-LAB-INPUT` chain, applied
by `scripts/harden-lab-egress.sh` at boot, every five minutes, and when the
platform ensures isolation. `INPUT` drops are required because host-local
services such as SSH never traverse `DOCKER-USER`.

Residual risk: DNS uses Docker's embedded resolver and can still reach upstream
resolvers from the host, so DNS tunnelling is not blocked by these rules. Treat
it as an exfiltration channel to close with an internal resolver if required.

## Validation

- `scripts/audit-lab-isolation.py` checks the host network rules.
- The workspace regression spawns a live RangeBox and verifies the desktop,
  flag dock, and stop path.
- Two builds from the pinned Kali digest and SecLists commit are expected to be
  equivalent; changing either input requires a new image validation run.
