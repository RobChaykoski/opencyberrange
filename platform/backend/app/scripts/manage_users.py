"""Operator user management for a running OpenCyberRange deployment.

Runs inside the backend container so it uses the same password policy, the same
Argon2id hasher, and the same session revocation as the web application:

    docker compose exec backend python -m app.scripts.manage_users list

    docker compose exec backend python -m app.scripts.manage_users \\
        reset-password alice --generate

    docker compose exec backend python -m app.scripts.manage_users \\
        set-role alice instructor

Passwords are read from a prompt or stdin, never from argv: an argument is
visible in the process table and in shell history. Nothing here writes a
password to a log file.
"""

from __future__ import annotations

import argparse
import asyncio
import getpass
import os
import secrets
import string
import sys

from fastapi import HTTPException

from app.auth import (
    bump_security_version,
    revoke_all_user_tokens,
    set_user_password,
    validate_privileged_password,
)
from app.database import SessionLocal
from app.models import User
from app.schemas import _password_policy_error
from app.services import password_breach, security_events

ROLES = ("student", "instructor", "admin")
PASSWORD_ALPHABET = string.ascii_letters + string.digits + "!@#$%^&*-_=+"


class CommandError(Exception):
    """A user-facing failure. The message is safe to print."""


def _operator() -> str:
    # `docker exec` often has no USER or LOGNAME, and getpass.getuser() raises
    # OSError rather than returning a fallback. Never let attribution abort a
    # password reset that has already been committed.
    for key in ("OC_OPERATOR", "SUDO_USER", "USER", "LOGNAME"):
        value = os.environ.get(key)
        if value:
            return value
    try:
        return getpass.getuser()
    except (OSError, KeyError):
        return "unknown"


def _audit(event_type: str, user: User, detail: dict) -> None:
    payload = {"source": "manage_users_cli", "operator": _operator()}
    payload.update(detail)
    try:
        security_events.record(
            event_type,
            target_type="user",
            target_id=user.id,
            target_label=user.username,
            detail=payload,
        )
    except Exception as exc:  # noqa: BLE001 - audit must not undo the action
        print(f"warning: could not record {event_type}: {exc}", file=sys.stderr)


def _find_user(db, username: str) -> User:
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise CommandError(f"no user named {username!r}")
    return user


def _active_admins(db) -> int:
    return (
        db.query(User)
        .filter(User.role == "admin", User.is_active.is_(True))
        .count()
    )


def _assert_not_last_admin(db, user: User) -> None:
    if user.role == "admin" and user.is_active and _active_admins(db) <= 1:
        raise CommandError(
            "refusing to remove the last active administrator; "
            "promote another account first"
        )


def _random_password(length: int) -> str:
    required = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
    ]
    rest = [secrets.choice(PASSWORD_ALPHABET) for _ in range(length - len(required))]
    characters = required + rest
    secrets.SystemRandom().shuffle(characters)
    return "".join(characters)


def generate_password(length: int = 20) -> str:
    """Return a random password that satisfies the application policy.

    Guarantees at least one upper, lower, and digit character, then retries if
    the result happens to contain a simple sequence ("Qwer") that the policy
    rejects. The retry is what makes the guarantee true; a random draw can
    otherwise produce a keyboard run.
    """
    length = max(length, 12)
    for _ in range(100):
        candidate = _random_password(length)
        if _password_policy_error(candidate) is None:
            return candidate
    raise RuntimeError("could not generate a policy-compliant password")


def _check_policy(user: User, password: str) -> None:
    error = _password_policy_error(
        password,
        username=user.username,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
    )
    if error:
        raise CommandError(error)
    if user.role in ("instructor", "admin"):
        error = validate_privileged_password(password)
        if error:
            raise CommandError(error)


def _check_breach(db, password: str) -> None:
    try:
        asyncio.run(password_breach.enforce_password_breach_check(db, password))
    except HTTPException as exc:
        raise CommandError(str(exc.detail)) from exc


def reset_password(db, user: User, password: str, *, force_change: bool) -> None:
    _check_policy(user, password)
    _check_breach(db, password)

    set_user_password(user, password)
    # An operator reset is also the recovery path for a locked account.
    user.is_locked = False
    user.failed_attempts = 0
    user.locked_at = None
    # Privileged accounts always rotate again at next sign-in.
    user.must_change_password = force_change or user.role in ("instructor", "admin")
    db.commit()

    # Without this the old password holder keeps a live session.
    revoke_all_user_tokens(user.username)
    _audit(
        "auth.password_reset",
        user,
        # Not "must_change_password": the event redactor treats any key
        # containing "pass" as a secret and would replace the value.
        {"sessions_revoked": True, "must_rotate_at_login": bool(user.must_change_password)},
    )


def change_role(db, user: User, role: str) -> None:
    if role not in ROLES:
        raise CommandError(f"role must be one of: {', '.join(ROLES)}")
    if role == user.role:
        raise CommandError(f"{user.username} already has role {role}")
    if role != "admin":
        _assert_not_last_admin(db, user)

    previous = user.role
    user.role = role
    bump_security_version(user)
    db.commit()
    revoke_all_user_tokens(user.username)
    _audit("auth.role_changed", user, {"from": previous, "to": role})


def set_active(db, user: User, active: bool) -> None:
    if active == bool(user.is_active):
        raise CommandError(
            f"{user.username} is already {'active' if active else 'disabled'}"
        )
    if not active:
        _assert_not_last_admin(db, user)

    user.is_active = active
    if active:
        user.is_locked = False
        user.failed_attempts = 0
        user.locked_at = None
    bump_security_version(user)
    db.commit()
    revoke_all_user_tokens(user.username)
    _audit("auth.account_enabled" if active else "auth.account_disabled", user, {})


def unlock(db, user: User) -> None:
    if not user.is_locked and not user.failed_attempts:
        raise CommandError(f"{user.username} is not locked")
    user.is_locked = False
    user.failed_attempts = 0
    user.locked_at = None
    db.commit()
    _audit("auth.account_unlocked", user, {})


def _read_password(args) -> tuple[str, bool]:
    """Return (password, generated)."""
    if args.generate:
        return generate_password(args.length), True
    if args.password_stdin:
        value = sys.stdin.readline().rstrip("\n")
        if not value:
            raise CommandError("--password-stdin received an empty line")
        return value, False
    if not sys.stdin.isatty():
        raise CommandError(
            "no terminal for a password prompt; use --generate or --password-stdin"
        )
    first = getpass.getpass("New password: ")
    second = getpass.getpass("Repeat password: ")
    if first != second:
        raise CommandError("passwords do not match")
    return first, False


def _confirm(args, action: str, username: str) -> None:
    if args.yes or not sys.stdin.isatty():
        return
    answer = input(f"{action} {username}? [y/N] ").strip().lower()
    if answer not in ("y", "yes"):
        raise CommandError("cancelled")


def _print_users(rows) -> None:
    header = f"{'ID':>5}  {'USERNAME':<24} {'ROLE':<10} {'ACTIVE':<6} {'LOCKED':<6} MFA"
    print(header)
    print("-" * len(header))
    for user in rows:
        print(
            f"{user.id:>5}  {user.username:<24} {user.role:<10} "
            f"{'yes' if user.is_active else 'no':<6} "
            f"{'yes' if user.is_locked else 'no':<6} "
            f"{'on' if getattr(user, 'mfa_enabled', False) else 'off'}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.scripts.manage_users",
        description="List users and reset passwords or roles inside the backend.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    list_cmd = sub.add_parser("list", help="list accounts")
    list_cmd.add_argument("--role", choices=ROLES, help="only this role")
    list_cmd.add_argument("--disabled", action="store_true", help="only disabled accounts")

    reset = sub.add_parser("reset-password", help="set a new password")
    reset.add_argument("username")
    reset.add_argument("--generate", action="store_true", help="generate and print one")
    reset.add_argument("--length", type=int, default=20, help="generated length (default 20)")
    reset.add_argument(
        "--password-stdin",
        action="store_true",
        help="read one line from stdin instead of prompting",
    )
    reset.add_argument(
        "--no-force-change",
        action="store_true",
        help="do not require a change at next sign-in",
    )
    reset.add_argument("--yes", action="store_true", help="skip the confirmation")

    role = sub.add_parser("set-role", help="change an account role")
    role.add_argument("username")
    role.add_argument("role", choices=ROLES)
    role.add_argument("--yes", action="store_true", help="skip the confirmation")

    disable = sub.add_parser("disable", help="disable an account")
    disable.add_argument("username")
    disable.add_argument("--yes", action="store_true", help="skip the confirmation")

    enable = sub.add_parser("enable", help="re-enable an account")
    enable.add_argument("username")
    enable.add_argument("--yes", action="store_true", help="skip the confirmation")

    unlock_cmd = sub.add_parser("unlock", help="clear a lockout")
    unlock_cmd.add_argument("username")
    unlock_cmd.add_argument("--yes", action="store_true", help="skip the confirmation")

    return parser


def run(args) -> int:
    db = SessionLocal()
    try:
        if args.command == "list":
            query = db.query(User)
            if args.role:
                query = query.filter(User.role == args.role)
            if args.disabled:
                query = query.filter(User.is_active.is_(False))
            _print_users(query.order_by(User.username).all())
            return 0

        user = _find_user(db, args.username)

        if args.command == "reset-password":
            _confirm(args, "Reset the password for", user.username)
            password, generated = _read_password(args)
            reset_password(
                db, user, password, force_change=not args.no_force_change
            )
            print(f"Password reset for {user.username}.")
            if user.must_change_password:
                print("The account must choose a new password at next sign-in.")
            if generated:
                print("Temporary password (shown once, not logged):")
                print(password)
            return 0

        if args.command == "set-role":
            _confirm(args, f"Change {user.username} to", args.role)
            change_role(db, user, args.role)
            print(f"{user.username} is now {args.role}.")
            return 0

        if args.command == "disable":
            _confirm(args, "Disable", user.username)
            set_active(db, user, False)
            print(f"{user.username} disabled.")
            return 0

        if args.command == "enable":
            _confirm(args, "Enable", user.username)
            set_active(db, user, True)
            print(f"{user.username} enabled.")
            return 0

        if args.command == "unlock":
            _confirm(args, "Unlock", user.username)
            unlock(db, user)
            print(f"{user.username} unlocked.")
            return 0

        raise CommandError(f"unknown command {args.command}")
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run(args)
    except CommandError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
