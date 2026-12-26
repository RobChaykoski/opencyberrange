#!/usr/bin/env python3
"""Offline deterministic case simulator shared by the integrated ready labs.

The simulator reads a per-lab fixture (synthetic evidence only) and the flag from
the environment. It serves read-only case data and accepts the evidence marker
before returning the completion token. It has no network clients and never
writes to disk.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG") or os.environ.get("LAB_FLAG") or "OCR{flag_not_set}"
FIXTURE_PATH = os.environ.get("LAB_FIXTURE", "/app/fixture.json")

with open(FIXTURE_PATH, encoding="utf-8") as handle:
    FIXTURE = json.load(handle)

PROOF = str(FIXTURE.get("proof") or "")
LAB_ID = str(FIXTURE.get("lab_id") or "lab")
ENDPOINTS = FIXTURE.get("endpoints") or {}
CASE_FIELDS = (
    "lab_id",
    "title",
    "scenario",
    "objective",
    "environment",
    "tasks",
    "report_questions",
    "defensive_takeaway",
)


def _matches_proof(values) -> bool:
    if not PROOF:
        return False
    wanted = PROOF.strip().lower()
    return any(str(value).strip().lower() == wanted for value in values)


def _flatten(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from _flatten(item)
    elif isinstance(value, list):
        for item in value:
            yield from _flatten(item)
    elif value is not None:
        yield str(value)


class Handler(BaseHTTPRequestHandler):
    server_version = "OpenCyberRangeSimulator/1.0"

    def log_message(self, fmt, *args):  # noqa: A003 - stdlib handler API
        return

    def _send(self, status, body, content_type="application/json"):
        if isinstance(body, (dict, list)):
            payload = (json.dumps(body, indent=2, sort_keys=True) + "\n").encode("utf-8")
            content_type = "application/json"
        elif isinstance(body, str):
            payload = body.encode("utf-8")
        else:
            payload = body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _render_endpoint(self, path):
        value = ENDPOINTS[path]
        if isinstance(value, str):
            if path.endswith(".jsonl"):
                lines = [
                    json.dumps({"marker": PROOF, "note": "synthetic case marker"}),
                    json.dumps({"line": value}),
                ]
                return ("\n".join(lines) + "\n").encode("utf-8"), "application/x-ndjson"
            if path.endswith((".yml", ".yaml", ".eml", ".txt", ".md")):
                if "\n" not in value and not value.startswith(("title:", "From:", "version:", "kind:")):
                    value = value + "\n"
                return value.encode("utf-8"), "text/plain; charset=utf-8"
            return (json.dumps({"value": value, "marker": PROOF}) + "\n").encode("utf-8"), "application/json"
        if isinstance(value, list):
            if path.endswith(".jsonl"):
                lines = []
                for item in value:
                    if PROOF and PROOF not in json.dumps(item):
                        if isinstance(item, dict):
                            item = {**item, "marker": PROOF}
                        else:
                            item = {"item": item, "marker": PROOF}
                    lines.append(json.dumps(item, sort_keys=True))
                return ("\n".join(lines) + "\n").encode("utf-8"), "application/x-ndjson"
            return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8"), "application/json"
        if isinstance(value, dict) and "yaml" in value:
            text = str(value["yaml"])
            if PROOF and PROOF not in text:
                text = text.rstrip() + f"\ncase_marker: {PROOF}\n"
            return text.encode("utf-8"), "text/plain; charset=utf-8"
        if isinstance(value, dict) and PROOF and PROOF not in json.dumps(value):
            value = {**value, "marker": PROOF}
        return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8"), "application/json"

    def _find_endpoint(self, path):
        if path in ENDPOINTS:
            return path
        trimmed = path.rstrip("/")
        if trimmed in ENDPOINTS:
            return trimmed
        return None

    def do_GET(self):  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        if path in ("/health", "/healthz"):
            return self._send(200, {"status": "ok", "lab_id": LAB_ID})
        if path in ("/", "/api/case"):
            return self._send(200, {field: FIXTURE.get(field) for field in CASE_FIELDS})
        if path in ("/api/evidence", "/evidence"):
            return self._send(
                200,
                {
                    "lab_id": LAB_ID,
                    "marker": PROOF,
                    "records": FIXTURE.get("records") or [],
                },
            )
        if path in ("/flag", "/submit", "/api/flag"):
            values = query.get("proof", []) + query.get("marker", [])
            if _matches_proof(values):
                return self._send(200, {"accepted": True, "flag": FLAG})
            return self._send(403, {"accepted": False, "error": "evidence proof required"})
        endpoint = self._find_endpoint(path)
        if endpoint is not None:
            payload, content_type = self._render_endpoint(endpoint)
            return self._send(200, payload, content_type)
        return self._send(404, {"error": "not found", "path": path})

    def do_POST(self):  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(min(length, 65536))
        try:
            payload = json.loads(raw.decode("utf-8")) if raw else {}
        except (ValueError, UnicodeDecodeError):
            payload = raw.decode("utf-8", "replace")
        values = list(_flatten(payload)) + parse_qs(parsed.query).get("proof", [])
        if path in ("/flag", "/submit", "/api/flag"):
            if _matches_proof(values):
                return self._send(200, {"accepted": True, "flag": FLAG})
            return self._send(403, {"accepted": False, "error": "evidence proof required"})
        endpoint = self._find_endpoint(path)
        if endpoint is not None:
            return self._send(
                200,
                {
                    "accepted": True,
                    "path": path,
                    "lab_id": LAB_ID,
                    "recorded": True,
                    "marker": PROOF,
                },
            )
        return self._send(404, {"error": "not found", "path": path})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
