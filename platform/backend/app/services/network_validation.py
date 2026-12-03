"""Validation for addresses that reach privileged network commands.

Several code paths interpolate a stored address into a shell script that runs
in a ``--privileged`` container or a WireGuard ``PostUp`` hook. Those values are
server-generated today, but a corrupt or hand-edited database row would become
host command execution. Anything that is not a canonical IP literal is refused
here, so the value can never carry shell syntax.

Use :func:`require_ip_literal` at the point the value is read, not only at the
point the row is written: existing rows are not re-validated by a new writer.
"""

from __future__ import annotations

import ipaddress

__all__ = ["require_ip_literal"]


def require_ip_literal(value: object, *, label: str = "address") -> str:
    """Return ``value`` as a canonical IPv4/IPv6 literal.

    Raises:
        ValueError: if ``value`` is empty, not a bare IP address, or carries
            anything beyond the address itself (a prefix length, a port, a
            hostname, or shell syntax).
    """
    text = str(value if value is not None else "").strip()
    if not text:
        raise ValueError(f"{label} is missing")
    try:
        address = ipaddress.ip_address(text)
    except ValueError as exc:
        raise ValueError(f"{label} is not a valid IP address: {text[:64]!r}") from exc
    return str(address)
