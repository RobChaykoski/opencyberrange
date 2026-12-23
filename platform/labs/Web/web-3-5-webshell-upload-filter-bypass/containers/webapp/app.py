#!/usr/bin/env python3
"""Trailline - KYC Upload Filter Bypass to Web Shell.

A deliberately vulnerable, dependency-free practice target that simulates an
IIS portal KYC upload form. The extension filter is case-sensitive, so a file
named ``x.ashx`` is rejected while ``x.ASHX`` is accepted. When an accepted
script file is requested, the target simulates the output of a simple web shell
command parameter (``c``).

The "web shell" is simulated in-process with an allowlist of fictional command
outputs. No real operating-system command is executed in this container.
"""

from __future__ import annotations

import html
import os
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{webshell_upload_flag_not_set}")

UPLOADS: dict[tuple[str, str], str] = {}
LIVE_LOG: list[str] = []

INCIDENT_LOG = """\
2026-12-06 19:35:30 POST /kyc/upload customer=CUS-100007 file="x.ashx" decision=rejected saved=- ua="curl/7.88.1"
2026-12-06 19:35:59 POST /kyc/upload customer=CUS-100007 file="x.ASHX" decision=accepted saved=/uploads/kyc/CUS-100007/x.ASHX ua="curl/7.88.1"
2026-12-06 19:36:21 POST /kyc/upload customer=CUS-777777 file="y.ASHX" decision=accepted saved=/uploads/kyc/CUS-777777/y.ASHX ua="curl/7.88.1"
2026-12-06 19:39:29 GET /uploads/kyc/CUS-777777/y.ASHX?c=whoami 200 42 ua="curl/7.88.1"
2026-12-06 19:39:30 GET /uploads/kyc/CUS-777777/y.ASHX?c=hostname 200 12 ua="curl/7.88.1"
2026-12-06 19:41:06 GET /uploads/kyc/CUS-777777/y.ASHX?c=dir 200 188 ua="curl/7.88.1"
2026-12-06 20:16:24 GET /uploads/kyc/CUS-777777/y.ASHX?c=cat%20flag.txt 200 48 ua="curl/7.88.1"
""".splitlines()


def _run_web_shell(command: str, customer: str, filename: str) -> str:
    text = command.strip()
    lowered = text.lower()
    if lowered in ("whoami", "whoami.exe"):
        return "iis apppool\\MizanPay"
    if lowered in ("hostname",):
        return "web01"
    if lowered in ("id",):
        return "nt authority\\iusr"
    if lowered.startswith("dir") or lowered.startswith("ls"):
        return (
            f" Directory of C:\\inetpub\\mizanpay\\uploads\\kyc\\{customer}\n\n"
            f"{filename}\npassport.txt\nflag.txt\n"
        )
    if lowered.startswith("cat ") or lowered.startswith("type "):
        target = lowered.split(None, 1)[1].strip().strip('"')
        if "flag" in target:
            return FLAG
        if "passport" in target:
            return "CUS-100007 passport scan (synthetic training file)"
        return f"The system cannot find the file specified: {target}"
    if lowered.startswith("echo "):
        return text[5:]
    return f"'{text}' is not recognized as an internal or external command."


def _home() -> str:
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<title>Trailline KYC Portal</title></head><body>"
        "<h1>Trailline KYC Document Upload</h1>"
        "<p>Upload identity documents for a customer. Allowed types: PDF, JPG, PNG. "
        "Uploaded files are stored under <code>/uploads/kyc/&lt;customer&gt;/</code>.</p>"
        "<form method='post' action='/kyc/upload'>"
        "Customer: <input name='customer' value='CUS-100007'><br>"
        "File name: <input name='filename' value='passport.pdf'><br>"
        "File content: <input name='content' value='sample document'><br>"
        "<button>Upload</button></form>"
        "<p><a href='/logs/incident'>Incident-day access log</a></p>"
        "</body></html>"
    )


class Handler(BaseHTTPRequestHandler):
    server_version = "KycPortal/1.0"

    def log_message(self, format, *args):  # noqa: A002
        return

    def _send(self, status: int, body: str, content_type: str = "text/plain; charset=utf-8") -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _log(self, line: str) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        LIVE_LOG.append(f"{stamp} {line}")

    def do_POST(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/kyc/upload":
            self._send(404, "not found\n")
            return
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
        params = urllib.parse.parse_qs(body, keep_blank_values=True)
        customer = (params.get("customer") or [""])[0].strip()
        filename = (params.get("filename") or [""])[0].strip()
        content = (params.get("content") or [""])[0]
        user_agent = self.headers.get("User-Agent", "-")

        if (
            not customer
            or not filename
            or "/" in filename
            or "\\" in filename
            or ".." in filename
        ):
            line = f'customer={customer} file="{filename}" decision=rejected saved=- ua="{user_agent}"'
            self._log("POST /kyc/upload " + line)
            self._send(400, "decision=rejected reason=invalid_name\n")
            return

        # Deliberate defect: the extension check is case-sensitive, while the
        # downstream web server executes the file regardless of case.
        if filename.endswith((".ashx", ".aspx", ".php", ".jsp")):
            line = f'customer={customer} file="{filename}" decision=rejected saved=- ua="{user_agent}"'
            self._log("POST /kyc/upload " + line)
            self._send(200, "decision=rejected reason=blocked extension\n")
            return

        saved = f"/uploads/kyc/{customer}/{filename}"
        UPLOADS[(customer, filename)] = content
        line = f'customer={customer} file="{filename}" decision=accepted saved={saved} ua="{user_agent}"'
        self._log("POST /kyc/upload " + line)
        self._send(200, f"decision=accepted saved={saved}\n")

    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        user_agent = self.headers.get("User-Agent", "-")
        if parsed.path == "/health":
            self._send(200, "ok")
            return
        if parsed.path in ("/", "/index.html"):
            self._send(200, _home(), "text/html; charset=utf-8")
            return
        if parsed.path == "/logs/incident":
            self._send(200, "\n".join(INCIDENT_LOG) + "\n")
            return
        if parsed.path == "/logs":
            self._send(200, "\n".join(INCIDENT_LOG + LIVE_LOG) + "\n")
            return
        prefix = "/uploads/kyc/"
        if parsed.path.startswith(prefix):
            parts = parsed.path[len(prefix):].strip("/").split("/")
            if len(parts) != 2:
                self._send(404, "not found\n")
                return
            customer, filename = parts
            entry = UPLOADS.get((customer, filename))
            self._log(f'GET {parsed.path}?c={params.get("c", [""])[0]} ua="{user_agent}"')
            if entry is None:
                self._send(404, "not found\n")
                return
            lowered = filename.lower()
            if lowered.endswith((".ashx", ".aspx")):
                command = (params.get("c") or [""])[0]
                output = _run_web_shell(command, customer, filename) if command else "usage: ?c=<command>"
                self._send(200, output + "\n" if not output.endswith("\n") else output)
                return
            self._send(200, entry)
            return
        self._send(404, "not found\n")


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
