#!/usr/bin/env python3
"""Trailline - Tracking Portal SQL Injection to Database RCE.

A deliberately vulnerable, dependency-free practice target that simulates a
tracking page backed by PostgreSQL. The ``ref`` query parameter is concatenated
into a SQL string, so a learner can:

* confirm boolean-based injection (``' OR 1=1--``);
* read database identity with ``UNION SELECT``;
* run an operating-system command through ``COPY ... FROM PROGRAM`` on the
  database host and read the output back through a scratch table.

The PostgreSQL engine and shell are simulated in-process. No real SQL server
and no real operating-system command runs in this container. Only allowlisted
simulated output is returned.
"""

from __future__ import annotations

import html
import os
import re
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{tracking_portal_flag_not_set}")

# Deterministic synthetic ticket set. TX88000013 is the example ticket shown on
# the portal. The remaining rows exist so a boolean injection visibly expands
# the page from one row to the whole table.
TICKETS = [{"ref": "TX88000013", "customer": "CUS-440182", "status": "In transit", "city": "Denver"}]
for _number in range(1, 121):
    if _number == 13:
        continue
    TICKETS.append(
        {
            "ref": f"TX8800{_number:04d}",
            "customer": f"CUS-{440000 + _number:06d}",
            "status": "Delivered" if _number % 3 else "Exception",
            "city": ("Denver", "Phoenix", "Salt Lake City", "Boise")[_number % 4],
        }
    )

# In-memory scratch table written by the simulated COPY FROM PROGRAM.
TABLES: dict[str, str] = {}
ADMIN_USERS = {"support": {"role": "support"}}

LOG_LINES: list[str] = [
    "2026-12-06 18:46:13 GET /track?ref=TX88000013 200 1210 curl/6.0.2",
    "2026-12-06 18:46:14 GET /track?ref=TX88000013%27 500 812 curl/6.0.2",
    "2026-12-06 18:46:18 GET /track?ref=TX88000013%27%20OR%201=1-- 200 216311 curl/6.0.2",
    "2026-12-06 18:56:17 GET /track?ref=%27%20UNION%20SELECT%20version()%2Ccurrent_user%2Ccurrent_database()%2CNULL-- 200 1298 curl/6.0.2",
    "2026-12-06 19:02:59 GET /track?ref=TX88000013%27%3B%20UPDATE%20admin_users%20SET%20role%3D%27admin%27%20WHERE%20username%3D%27support%27%3B-- 200 1210 curl/6.0.2",
    "2026-12-06 19:20:13 GET /track?ref=TX'; COPY artex_out FROM PROGRAM 'id'; -- 200 1210 curl/6.0.2",
    "2026-12-06 19:20:14 GET /track?ref=%27%20UNION%20SELECT%20out%2CNULL%2CNULL%2CNULL%20FROM%20artex_out-- 200 1140 curl/6.0.2",
]


def _run_program(command: str) -> str:
    """Return simulated output for an allowlisted shell command string."""
    text = command.strip()
    lowered = text.lower()
    if "169.254.169.254" in text:
        return '{"compute":{"name":"lnx01","resourceGroup":"rg-prod-data","location":"centralus"}}'
    if lowered.startswith("cat ") and "flag" in lowered:
        return FLAG
    if lowered.startswith("cat ") and "etc/passwd" in lowered:
        return "root:x:0:0:root:/root:/bin/bash\npostgres:x:114:120:PostgreSQL:/var/lib/postgresql:/bin/bash"
    if lowered.startswith("id"):
        return "uid=114(postgres) gid=120(postgres) groups=120(postgres)"
    if lowered.startswith("whoami"):
        return "postgres"
    if lowered.startswith("hostname"):
        return "lnx01"
    if lowered.startswith("pwd"):
        return "/var/lib/postgresql"
    if lowered.startswith("ls"):
        return "base\nflag.txt\ntracking.sql"
    if lowered.startswith("uname"):
        return "Linux lnx01 6.8.0-azure #1 SMP x86_64 GNU/Linux"
    token = lowered.split()[0] if lowered.split() else ""
    return f"sh: 1: {token}: not found"


def _result_page(title: str, body: str) -> str:
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title></head><body>"
        f"{body}</body></html>"
    )


def _ticket_table(rows: list[dict[str, str]]) -> str:
    cells = "".join(
        f"<tr><td>{html.escape(row['ref'])}</td><td>{html.escape(row['customer'])}</td>"
        f"<td>{html.escape(row['status'])}</td><td>{html.escape(row['city'])}</td></tr>"
        for row in rows
    )
    return (
        "<table><tr><th>Reference</th><th>Customer</th><th>Status</th><th>City</th></tr>"
        f"{cells}</table>"
    )


def _evaluate_union(payload: str) -> str:
    """Evaluate a small, simulated subset of UNION SELECT expressions."""
    match = re.search(r"(?is)\bselect\s+(.*?)(?:\s+from\s+(\w+)|\s*--|$)", payload)
    if not match:
        return "ERROR: syntax error in UNION SELECT"
    expressions = match.group(1)
    table = (match.group(2) or "").lower()
    if table:
        if table in TABLES:
            return html.escape(TABLES[table])
        return f"ERROR: relation \"{html.escape(table)}\" does not exist"
    values: list[str] = []
    for raw in expressions.split(","):
        expr = raw.strip()
        lowered = expr.lower()
        if lowered == "null" or lowered == "":
            values.append("")
        elif lowered == "version()":
            values.append("PostgreSQL 16.4 on x86_64-pc-linux-gnu (Debian 16.4-1.pgdg120+1)")
        elif lowered == "current_user":
            values.append("postgres")
        elif lowered == "current_database()":
            values.append("trailline_tracking")
        elif lowered in ("current_schema()", "current_schema"):
            values.append("public")
        elif lowered.startswith("'") and lowered.endswith("'"):
            values.append(expr[1:-1])
        else:
            values.append(expr)
    return " | ".join(values)


def _handle_track(raw_ref: str) -> tuple[int, str]:
    ref = raw_ref
    if not ref.strip():
        return 400, _result_page("Missing reference", "<h1>Missing reference</h1><p>Provide a tracking reference.</p>")

    # Simulated SQL string concatenation: SELECT ... WHERE ref = '<ref>'
    lowered = ref.lower()
    if "copy" in lowered and "from program" in lowered:
        match = re.search(r"(?is)copy\s+(\w+)\s+from\s+program\s+'((?:[^']|'')*)'", ref)
        if not match:
            return 500, _result_page("SQL error", "<pre>ERROR: syntax error at or near &quot;COPY&quot;</pre>")
        table = match.group(1).lower()
        command = match.group(2).replace("''", "'")
        TABLES[table] = _run_program(command)
        return 200, _result_page("Query result", "<h1>COPY 1</h1><p>The command completed and one row was written.</p>")

    if "create table" in lowered:
        match = re.search(r"(?is)create\s+table\s+(?:if\s+not\s+exists\s+)?(\w+)", ref)
        if match:
            TABLES.setdefault(match.group(1).lower(), "")
        return 200, _result_page("Query result", "<h1>CREATE TABLE</h1>")

    if "delete from" in lowered:
        match = re.search(r"(?is)delete\s+from\s+(\w+)", ref)
        if match:
            TABLES[match.group(1).lower()] = ""
        return 200, _result_page("Query result", "<h1>DELETE 1</h1>")

    if "update" in lowered and "admin_users" in lowered:
        ADMIN_USERS["support"]["role"] = "admin"
        return 200, _result_page("Query result", "<h1>UPDATE 1</h1><p>The portal administrator record was changed.</p>")

    if re.search(r"(?is)\bor\s+1\s*=\s*1|\bor\s+'1'\s*=\s*'1", ref):
        body = f"<h1>{len(TICKETS)} tickets matched</h1>" + _ticket_table(TICKETS)
        return 200, _result_page("Tracking results", body)

    if "union" in lowered and "select" in lowered:
        value = _evaluate_union(ref)
        body = "<h1>Tracking result</h1><pre>" + value + "</pre>"
        return 200, _result_page("Tracking results", body)

    if "'" in ref:
        body = (
            "<h1>Database error</h1><pre>ERROR: syntax error at or near \"'\" "
            "LINE 1: SELECT ref, customer, status, city FROM tickets WHERE ref = '" + html.escape(ref) + "'</pre>"
            "<p>PostgreSQL 16.4</p>"
        )
        return 500, _result_page("SQL error", body)

    for ticket in TICKETS:
        if ticket["ref"] == ref:
            return 200, _result_page("Tracking result", _ticket_table([ticket]))

    return 404, _result_page("Tracking result", "<h1>No ticket found</h1>")


HOME = """<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Trailline Tracking</title></head>
<body><h1>Trailline Freight Tracking</h1>
<p>Enter a consignment reference to see its status.</p>
<form action='/track'><input name='ref' value='TX88000013'><button>Track</button></form>
<p><a href='/logs'>Access log</a> (training mirror)</p></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "TraillineTracking/1.0"

    def log_message(self, format, *args):  # noqa: A002
        return

    def _send(self, status: int, body: str, content_type: str = "text/html; charset=utf-8") -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        if parsed.path == "/health":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        if parsed.path in ("/", "/index.html"):
            self._send(200, HOME)
            return
        if parsed.path == "/track":
            raw_ref = (params.get("ref") or [""])[0]
            status, body = _handle_track(raw_ref)
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            user_agent = self.headers.get("User-Agent", "-")
            LOG_LINES.append(f"{stamp} GET {parsed.path}?ref={urllib.parse.quote(raw_ref, safe='')} {status} {len(body)} {user_agent}")
            self._send(status, body)
            return
        if parsed.path == "/logs":
            self._send(200, "\n".join(LOG_LINES) + "\n", "text/plain; charset=utf-8")
            return
        self._send(404, _result_page("Not found", "<h1>Not found</h1>"))


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
