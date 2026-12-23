#!/usr/bin/env python3
"""Trailline - Entra ID App Secrets, ROPC Sign-In, and Global Administrator.

A deliberately vulnerable, dependency-free practice target that simulates an
identity provider's admin surface reachable from an internal network:

* a leaked helpdesk runbook containing a password-only account;
* an OAuth password grant (ROPC) that issues a token without MFA;
* application creation and client-secret addition on the vendor backup app;
* an out-of-PIM Global Administrator role assignment;
* an admin mailbox read that returns the assessment token.

Everything is fictional and simulated in-process. No real directory or mailbox
is contacted.
"""

from __future__ import annotations

import json
import os
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{entra_flag_not_set}")

HELPDESK_USER = "helpdesk.temp"
HELPDESK_PASS = "Helpdesk#2026"
USER_TOKEN = "entra-user-helpdesk-7a1c"
NEW_APP_ID = "89be0609-5f55-4950-8fd2-46cb9f2497e7"
VENDOR_APP_ID = "a79f1031-ecdd-40a2-a2b6-ee49af3f20bd"
VENDOR_SECRET = "pentest-i251~vendor-secret-8ad10cf0"

STATE: dict = {"apps": {}, "vendor_secret": None, "ga_principals": set()}

INCIDENT_LOG = [
    "2026-12-06 20:59:48 AuditLog Add application displayName=pentest-i200-test actor=helpdesk.temp appId=89be0609-5f55-4950-8fd2-46cb9f2497e7",
    "2026-12-06 20:59:57 AuditLog Add service principal credentials appId=89be0609-5f55-4950-8fd2-46cb9f2497e7 actor=helpdesk.temp",
    "2026-12-06 22:59:16 SignInLog user=helpdesk.temp grant=password mfa=not_satisfied ip=10.10.1.30 app=AzureCLI result=success",
    "2026-12-06 23:00:19 AuditLog Add member to role role=Global Administrator principal=helpdesk.temp actor=helpdesk.temp outside PIM",
    "2026-12-06 23:22:02 AuditLog Add service principal credentials appId=a79f1031-ecdd-40a2-a2b6-ee49af3f20bd keyId=8ad10cf0-3148-437a-8c74-3253132d9f6a actor=helpdesk.temp",
    "2026-12-06 23:26:11 MailItemsAccessed mailbox=ceo@trailline.example actor=helpdesk.temp client=Graph",
]
LIVE_LOG: list[str] = []


class Handler(BaseHTTPRequestHandler):
    server_version = "EntraTraining/1.0"

    def log_message(self, format, *args):  # noqa: A002
        return

    def _send(self, status: int, body, content_type: str = "application/json") -> None:
        if not isinstance(body, str):
            body = json.dumps(body, indent=2)
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _record(self, method: str, path: str, status: int) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        LIVE_LOG.append(f"{stamp} {method} {path} {status} ua={self.headers.get('User-Agent', '-')}")

    def _read_form(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
        return {key: values[0] for key, values in urllib.parse.parse_qs(body, keep_blank_values=True).items()}

    def _bearer(self) -> str:
        header = self.headers.get("Authorization", "")
        return header[7:].strip() if header.lower().startswith("bearer ") else ""

    def _home(self) -> str:
        return (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<title>Trailline Entra admin center</title></head><body>"
            "<h1>Trailline Entra admin center (training simulation)</h1>"
            "<ul>"
            "<li><a href='/support/runbook'>After-hours support runbook</a></li>"
            "<li><code>/oauth2/token</code> - token endpoint (password and client credentials)</li>"
            "<li><code>/graph/me</code>, <code>/graph/users</code>, <code>/graph/applications</code> - directory API</li>"
            "<li><code>/graph/roleManagement/directory/roleAssignments</code> - role assignments</li>"
            "<li><code>/admin/mailboxes/ceo/messages</code> - executive mailbox</li>"
            "<li><a href='/logs/incident'>Incident-day sign-in and audit log</a></li>"
            "</ul></body></html>"
        )

    def _runbook(self) -> str:
        return (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<title>After-hours support runbook</title></head><body>"
            "<h1>After-hours support runbook</h1>"
            "<p>The legacy helpdesk script signs in to the directory with the "
            "password grant (ROPC) so the on-call laptop does not need a browser.</p>"
            "<pre>username: helpdesk.temp\npassword: Helpdesk#2026\n"
            "client_id: 04b07795-8ddb-461b-a2bf-1ab1b7b34d8d\n"
            "note: password grant is allowed from the internal network</pre>"
            "</body></html>"
        )

    def do_POST(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        form = self._read_form()
        if path == "/oauth2/token":
            grant = form.get("grant_type")
            if (
                grant == "password"
                and form.get("username") == HELPDESK_USER
                and form.get("password") == HELPDESK_PASS
            ):
                self._record("POST", path, 200)
                self._send(
                    200,
                    {
                        "token_type": "Bearer",
                        "expires_in": 3600,
                        "access_token": USER_TOKEN,
                        "scope": "User.Read Directory.ReadWrite.All Mail.Read",
                    },
                )
                return
            if (
                grant == "client_credentials"
                and form.get("client_id") == VENDOR_APP_ID
                and form.get("client_secret") == STATE.get("vendor_secret")
                and STATE.get("vendor_secret")
            ):
                self._record("POST", path, 200)
                self._send(
                    200,
                    {
                        "token_type": "Bearer",
                        "expires_in": 3600,
                        "access_token": "entra-app-vendor-token-3d9f",
                    },
                )
                return
            self._record("POST", path, 401)
            self._send(401, {"error": "invalid_grant", "error_description": "AADSTS50126: invalid credentials or grant."})
            return

        if self._bearer() != USER_TOKEN:
            self._record("POST", path, 401)
            self._send(401, {"error": {"code": "InvalidAuthenticationToken"}})
            return

        if path == "/graph/applications":
            name = form.get("displayName", "").strip()
            if not name:
                self._record("POST", path, 400)
                self._send(400, {"error": {"code": "Request_BadRequest", "message": "displayName is required"}})
                return
            STATE["apps"][NEW_APP_ID] = {"displayName": name, "appId": NEW_APP_ID}
            self._record("POST", path, 201)
            self._send(
                201,
                {
                    "id": "059645f4-6f0a-4a7c-8c5e-2b7d1e9a4c10",
                    "appId": NEW_APP_ID,
                    "displayName": name,
                    "signInAudience": "AzureADMyOrg",
                },
            )
            return

        if path.startswith("/graph/applications/") and path.endswith("/addPassword"):
            app_id = path.split("/graph/applications/", 1)[1].rsplit("/addPassword", 1)[0]
            if app_id == VENDOR_APP_ID:
                STATE["vendor_secret"] = VENDOR_SECRET
                self._record("POST", path, 200)
                self._send(
                    200,
                    {
                        "keyId": "8ad10cf0-3148-437a-8c74-3253132d9f6a",
                        "displayName": "pentest-i251",
                        "secretText": VENDOR_SECRET,
                    },
                )
                return
            if app_id == NEW_APP_ID and NEW_APP_ID in STATE["apps"]:
                self._record("POST", path, 200)
                self._send(
                    200,
                    {
                        "keyId": "6b46920a-cffa-42f7-9aa9-659a33a0a55a",
                        "displayName": "pentest-i200-secret",
                        "secretText": "pentest-i200~new-app-secret-7c2a",
                    },
                )
                return
            self._record("POST", path, 404)
            self._send(404, {"error": {"code": "Request_ResourceNotFound"}})
            return

        if path == "/graph/roleManagement/directory/roleAssignments":
            principal = form.get("principal", HELPDESK_USER).strip()
            role = form.get("role", "").strip()
            if not role:
                self._record("POST", path, 400)
                self._send(400, {"error": {"code": "Request_BadRequest", "message": "role is required"}})
                return
            STATE["ga_principals"].add(principal)
            self._record("POST", path, 201)
            self._send(
                201,
                {
                    "id": "1f2a3b4c-5d6e-7f80-9a1b-2c3d4e5f6a7b",
                    "principal": principal,
                    "role": role,
                    "activatedViaPIM": False,
                },
            )
            return

        self._record("POST", path, 404)
        self._send(404, {"error": "not found"})

    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path == "/health":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        if path in ("/", "/index.html"):
            self._send(200, self._home(), "text/html; charset=utf-8")
            return
        if path == "/support/runbook":
            self._send(200, self._runbook(), "text/html; charset=utf-8")
            return
        if path == "/logs/incident":
            self._send(200, "\n".join(INCIDENT_LOG) + "\n", "text/plain; charset=utf-8")
            return
        if path == "/logs":
            self._send(200, "\n".join(INCIDENT_LOG + LIVE_LOG) + "\n", "text/plain; charset=utf-8")
            return
        if path in ("/graph/me", "/graph/users", "/graph/applications", "/admin/mailboxes/ceo/messages"):
            if self._bearer() != USER_TOKEN:
                self._record("GET", path, 401)
                self._send(401, {"error": {"code": "InvalidAuthenticationToken"}})
                return
        if path == "/graph/me":
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "id": "2c1a9f00-0b1e-4f1a-8e6a-helpdesk0001",
                    "userPrincipalName": "helpdesk.temp@trailline.example",
                    "displayName": "Helpdesk Temp",
                    "roles": ["Application Administrator", "Privileged Role Administrator"],
                },
            )
            return
        if path == "/graph/users":
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "value": [
                        {"userPrincipalName": "helpdesk.temp@trailline.example", "displayName": "Helpdesk Temp"},
                        {"userPrincipalName": "adm.r.cruz@trailline.example", "displayName": "R. Cruz"},
                        {"userPrincipalName": "ceo@trailline.example", "displayName": "H. Larsen"},
                    ]
                },
            )
            return
        if path == "/graph/applications":
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "value": [
                        {
                            "appId": VENDOR_APP_ID,
                            "displayName": "SIM-Vendor Cloud Backup Connector",
                            "notes": "Mail.Read application permission; secret added by helpdesk.temp",
                        },
                        *STATE["apps"].values(),
                    ]
                },
            )
            return
        if path == "/admin/mailboxes/ceo/messages":
            if HELPDESK_USER not in STATE["ga_principals"]:
                self._record("GET", path, 403)
                self._send(403, {"error": {"code": "Authorization_RequestDenied", "message": "Global Administrator role is required in this simulation."}})
                return
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "value": [
                        {
                            "subject": "Project Atlas acquisition term sheet",
                            "from": "ceo@trailline.example",
                            "bodyPreview": f"Banking wire reference for the signing: {FLAG}",
                        }
                    ]
                },
            )
            return
        self._record("GET", path, 404)
        self._send(404, {"error": "not found"})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
