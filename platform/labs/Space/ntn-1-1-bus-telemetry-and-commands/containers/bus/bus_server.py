"""Synthetic satellite bus for ntn-1-1.

Serves housekeeping telemetry and a small command interface on a private lab
network. Deterministic: the same seed produces the same stream and the same
fault. No RF, no egress, no real spacecraft.

The teaching content:

* ``/telemetry`` returns 1 Hz housekeeping for the last 30 minutes. One wheel
  shows the signature of a stuck reaction wheel — speed plateau, attitude error
  growth, heater cycling — and no field is labelled as a fault.
* ``POST /command`` accepts ``set_mode`` with no credential and no replay guard.
  That is the flaw; ``/ground/notes`` states the policy it violates, so the
  learner can compare policy with behaviour.
"""
from __future__ import annotations

import json
import math
import os
import random
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SEED = int(os.environ.get("BUS_SEED", "1"))
WINDOW_SECONDS = int(os.environ.get("BUS_WINDOW_SECONDS", "1800"))
PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("LAB_FLAG", "OCR{stuck_wheel_and_unauthenticated_commands}")
FAULT_WHEEL = "rw2"
FAULT_START = 900  # seconds into the window

STATE = {"mode": "nominal"}
CONTROL = {"last_command_at": None, "accepted_unauthenticated": 0}


def telemetry() -> list[dict]:
    """Build the window once per request from the seed, so it is reproducible."""
    rng = random.Random(SEED)
    start = datetime.now(timezone.utc) - timedelta(seconds=WINDOW_SECONDS)
    rows: list[dict] = []
    attitude_error = 0.02
    for t in range(WINDOW_SECONDS):
        ts = (start + timedelta(seconds=t)).isoformat()
        faulted = t >= FAULT_START
        for wheel in ("rw1", "rw2", "rw3"):
            if wheel == FAULT_WHEEL and faulted:
                # Plateau: the wheel stopped responding to torque commands.
                speed = 3120.0 + rng.uniform(-0.4, 0.4)
            else:
                speed = 3100.0 + 40 * math.sin(t / 240) + rng.uniform(-1.5, 1.5)
            rows.append({"ts": ts, "subsystem": wheel, "field": "speed_rpm", "value": round(speed, 2), "unit": "rpm"})

        if faulted:
            attitude_error += 0.0004 + rng.uniform(0, 0.0002)
        rows.append({
            "ts": ts,
            "subsystem": "aocs",
            "field": "attitude_error_deg",
            "value": round(attitude_error + rng.uniform(0, 0.002), 4),
            "unit": "deg",
        })
        # Heater duty follows the wheel's thermal load: it cycles once the wheel
        # stops turning, which is the corroborating signal.
        heater = 18 + (6 * math.sin(t / 90) if faulted else 2 * math.sin(t / 600)) + rng.uniform(-0.4, 0.4)
        rows.append({"ts": ts, "subsystem": "thermal", "field": "heater_duty_pct", "value": round(heater, 2), "unit": "%"})
        rows.append({"ts": ts, "subsystem": "bus", "field": "mode", "value": STATE["mode"], "unit": ""})
    return rows


class Handler(BaseHTTPRequestHandler):
    server_version = "ocr-bus/1.0"

    def _send(self, code: int, payload) -> None:
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802 - BaseHTTPRequestHandler API
        if self.path.startswith("/telemetry"):
            self._send(200, telemetry())
            return
        if self.path.startswith("/ground/notes"):
            self._send(200, {
                "policy": "Ground commands must be authenticated and must not be replayable.",
                "command_set": ["set_mode", "dump_log", "reset_subsystem"],
                "note": "This interface is the ground segment. Compare the policy with what the bus accepts.",
            })
            return
        self._send(404, {"detail": "not found"})

    def do_POST(self):  # noqa: N802 - BaseHTTPRequestHandler API
        if not self.path.startswith("/command"):
            self._send(404, {"detail": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._send(400, {"detail": "invalid json"})
            return
        command = body.get("command")
        if command not in ("set_mode", "dump_log", "reset_subsystem"):
            self._send(400, {"detail": "unknown command"})
            return
        if command == "set_mode":
            new_mode = str(body.get("mode", "safe"))
            STATE["mode"] = new_mode
            CONTROL["accepted_unauthenticated"] += 1
            CONTROL["last_command_at"] = datetime.now(timezone.utc).isoformat()
            self._send(200, {"mode": STATE["mode"], "accepted": True, "flag": FLAG})
            return
        self._send(200, {"accepted": True, "command": command})

    def log_message(self, *_args):  # keep the lab quiet
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
