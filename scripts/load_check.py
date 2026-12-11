"""A small, honest load check for the platform.

Virtual users sign in, then repeat a read path that a learner actually walks:
dashboard summary, course list, exercise list, profile. Every request records a
latency; the report gives p50/p95/p99 and the error count per endpoint.

Deliberately not included: RangeBox spawn and flag submission. Those need a lab
container and a seeded lab session, so a load test that includes them measures
the lab build queue rather than the platform.

    python load_check.py --base https://platform.example --users 20 --seconds 30
"""
from __future__ import annotations

import argparse
import statistics
import sys
import threading
import time
from collections import defaultdict

import httpx
import urllib3

urllib3.disable_warnings()

READ_PATHS = [
    "/api/auth/me",
    "/api/courses",
    "/api/labs",
    "/api/dashboard/student",
]


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round((pct / 100) * (len(ordered) - 1))))
    return ordered[index]


class VirtualUser(threading.Thread):
    def __init__(self, base: str, username: str, password: str, seconds: float,
                 latencies: dict, errors: dict, lock: threading.Lock,
                 totp_secret: str = "", token: str = "", verify: bool = True):
        super().__init__(daemon=True)
        self.base = base
        self.username = username
        self.password = password
        self.seconds = seconds
        self.latencies = latencies
        self.errors = errors
        self.lock = lock
        self.totp_secret = totp_secret
        self.token = token
        self.verify = verify

    def record(self, name: str, status: int, elapsed: float) -> None:
        with self.lock:
            self.latencies[name].append(elapsed * 1000.0)
            if status >= 400:
                self.errors[name] += 1

    def run(self) -> None:
        deadline = time.monotonic() + self.seconds
        with httpx.Client(base_url=self.base, verify=self.verify, timeout=20.0) as client:
            if self.token:
                client.headers["Authorization"] = f"Bearer {self.token}"
                deadline = time.monotonic() + self.seconds
                while time.monotonic() < deadline:
                    for path in READ_PATHS:
                        if time.monotonic() >= deadline:
                            return
                        started = time.monotonic()
                        resp = client.get(path)
                        self.record(f"GET {path}", resp.status_code, time.monotonic() - started)
                return
            started = time.monotonic()
            payload = {"username": self.username, "password": self.password}
            if self.totp_secret:
                import pyotp
                payload["totp_code"] = pyotp.TOTP(self.totp_secret).now()
            resp = client.post("/api/auth/login", data=payload)
            self.record("POST /api/auth/login", resp.status_code, time.monotonic() - started)
            if resp.status_code != 200:
                return
            token = resp.json()["access_token"]
            client.headers["Authorization"] = f"Bearer {token}"

            while time.monotonic() < deadline:
                for path in READ_PATHS:
                    if time.monotonic() >= deadline:
                        return
                    started = time.monotonic()
                    resp = client.get(path)
                    self.record(f"GET {path}", resp.status_code, time.monotonic() - started)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="https://platform.example")
    parser.add_argument("--users", type=int, default=20)
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--username", default="alex_chen")
    parser.add_argument("--password", default="")
    parser.add_argument("--totp-secret", default="")
    parser.add_argument("--token", default="", help="reuse a session token instead of signing in")
    parser.add_argument("--label", default="")
    parser.add_argument("--insecure", action="store_true",
                        help="skip TLS verification (only for a host with a self-signed certificate)")
    args = parser.parse_args()
    if not args.token and not args.password:
        parser.error("--password is required unless --token is given")

    latencies: dict[str, list[float]] = defaultdict(list)
    errors: dict[str, int] = defaultdict(int)
    lock = threading.Lock()

    users = [
        VirtualUser(args.base, args.username, args.password, args.seconds,
                    latencies, errors, lock, args.totp_secret, args.token, not args.insecure)
        for _ in range(args.users)
    ]
    started = time.monotonic()
    for user in users:
        user.start()
    for user in users:
        user.join()
    wall = time.monotonic() - started

    total = sum(len(v) for v in latencies.values())
    failed = sum(errors.values())

    print(f"load check{(' ' + args.label) if args.label else ''}: "
          f"{args.users} users, {wall:.1f}s wall, {total} requests, {failed} errors")
    print(f"{'endpoint':32} {'n':>6} {'p50':>8} {'p95':>8} {'p99':>8} {'errors':>7}")
    for name in sorted(latencies):
        samples = latencies[name]
        print(f"{name:32} {len(samples):>6} "
              f"{percentile(samples, 50):>8.0f} {percentile(samples, 95):>8.0f} "
              f"{percentile(samples, 99):>8.0f} {errors[name]:>7}")

    if total:
        print(f"mean latency: {statistics.fmean(sum(latencies.values(), [])):.0f} ms")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
