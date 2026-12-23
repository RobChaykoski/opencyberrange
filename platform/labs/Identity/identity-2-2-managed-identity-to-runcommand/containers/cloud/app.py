#!/usr/bin/env python3
"""Trailline - Managed Identity to Key Vault and Azure Run Command.

A deliberately vulnerable, dependency-free practice target that simulates the
cloud control plane reachable from a compromised web server:

* instance metadata token endpoint (IMDS-style, requires ``Metadata: true``);
* Key Vault secret listing and reads for the VM's managed identity token;
* an OAuth client-credentials token exchange for the deployment app;
* Azure Run Command and Custom Script Extension endpoints that run a simulated
  script as SYSTEM on a virtual machine.

Nothing is real: there is no Azure tenant, no Key Vault, no virtual machine, and
no command execution. Every output is fixed fictional training data.
"""

from __future__ import annotations

import json
import os
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{managed_identity_flag_not_set}")

VM_TOKEN = "imds-arm-token-5c1e7a"
KV_TOKEN = "imds-kv-token-9f2b4d"
DEPLOY_CLIENT_ID = "782c556c-af34-415b-be50-660359cdeb8d"
DEPLOY_SECRET_REF = "mizanpay-deploy-client-secret"
DEPLOY_SECRET = "deploy-secret-2f9a7c3e"
DEPLOY_TOKEN = "arm-deploy-token-782c556c"
VMS = {"web01", "lnx01", "dc01", "ca01", "fs01", "ws01", "ws02", "ws03", "ws04"}

SECRETS = {
    "mizanpay-deploy-client-secret": DEPLOY_SECRET,
    "app-mizanpay-db": "synthetic-db-connection-string",
    "mizanpay-backups-sas": "ss=b&srt=sco&sp=rl&se=2026-12-08",
}

INCIDENT_LOG = [
    "2026-12-06 19:39:39 KeyVault SecretList kv-mizanpay-app identity=web01-msi ua=curl/7.88.1",
    "2026-12-06 19:40:58 KeyVault SecretGet kv-mizanpay-app secret=mizanpay-deploy-client-secret identity=web01-msi ua=curl/7.88.1",
    "2026-12-06 19:43:33 ActivityLog Operation=MICROSOFT.COMPUTE/VIRTUALMACHINES/RUNCOMMAND/ACTION Status=Start Caller=782c556c-af34-415b-be50-660359cdeb8d CallerIpAddress=135.116.68.125 Resource=web01",
    "2026-12-06 19:46:02 ActivityLog Operation=MICROSOFT.COMPUTE/VIRTUALMACHINES/RUNCOMMAND/ACTION Status=Start Caller=782c556c-af34-415b-be50-660359cdeb8d CallerIpAddress=135.116.68.125 Resource=dc01",
    "2026-12-06 22:59:16 EntraSignIn user=helpdesk.temp grant=password mfa=not_satisfied ip=10.10.1.30 app=AzureCLI",
    "2026-12-06 23:45:43 ActivityLog Operation=MICROSOFT.COMPUTE/VIRTUALMACHINES/EXTENSIONS/WRITE Status=Start Caller=782c556c-af34-415b-be50-660359cdeb8d CallerIpAddress=37.27.52.19 Resource=dc01/mzc-bootstrap",
]
LIVE_LOG: list[str] = []


def _simulate_system_script(vm: str, script: str) -> str:
    text = script.strip()
    lowered = text.lower()
    lines: list[str] = []
    if "whoami" in lowered:
        lines.append("NT AUTHORITY\\SYSTEM")
    if "hostname" in lowered:
        lines.append(vm)
    if "flag" in lowered or "c:\\windows\\temp\\flag.txt" in lowered:
        lines.append(FLAG)
    if not lines:
        lines.append(f"script completed on {vm}")
    return "\n".join(lines)


class Handler(BaseHTTPRequestHandler):
    server_version = "CloudPathTraining/1.0"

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

    def _bearer(self) -> str:
        header = self.headers.get("Authorization", "")
        return header[7:].strip() if header.lower().startswith("bearer ") else ""

    def _home(self) -> str:
        return (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<title>web01 cloud control plane</title></head><body>"
            "<h1>web01 cloud identity and control plane (training simulation)</h1>"
            "<p>This console emulates the cloud endpoints reachable from the compromised "
            "web server. It is not a real Azure tenant.</p>"
            "<ul>"
            "<li><code>/metadata/identity/oauth2/token?resource=https://vault.azure.net</code> - instance metadata token (requires <code>Metadata: true</code>)</li>"
            "<li><code>/keyvault/secrets</code> - Key Vault list and read (bearer token)</li>"
            "<li><code>/oauth2/token</code> - OAuth client-credentials token exchange</li>"
            "<li><code>/arm/vms/&lt;vm&gt;/runCommand</code> - Azure Run Command (POST script)</li>"
            "<li><code>/arm/vms/&lt;vm&gt;/extensions/mzc-bootstrap</code> - Custom Script Extension rewrite</li>"
            "<li><a href='/logs/incident'>Incident-day activity and sign-in log</a></li>"
            "</ul></body></html>"
        )

    def _read_form(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
        return {key: values[0] for key, values in urllib.parse.parse_qs(body, keep_blank_values=True).items()}

    def do_POST(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path == "/oauth2/token":
            form = self._read_form()
            ok = (
                form.get("grant_type") == "client_credentials"
                and form.get("client_id") == DEPLOY_CLIENT_ID
                and form.get("client_secret") == DEPLOY_SECRET
            )
            self._record("POST", path, 200 if ok else 401)
            if not ok:
                self._send(401, {"error": "invalid_client", "error_description": "AADSTS7000215: Invalid client secret."})
                return
            self._send(
                200,
                {
                    "token_type": "Bearer",
                    "expires_in": 3599,
                    "access_token": DEPLOY_TOKEN,
                    "resource": "https://management.azure.com/",
                },
            )
            return
        parts = [part for part in path.split("/") if part]
        if len(parts) == 4 and parts[:2] == ["arm", "vms"] and parts[3] == "runCommand":
            vm = parts[2]
            if self._bearer() != DEPLOY_TOKEN:
                self._record("POST", path, 401)
                self._send(401, {"error": "unauthorized"})
                return
            if vm not in VMS:
                self._record("POST", path, 404)
                self._send(404, {"error": "virtual machine not found"})
                return
            form = self._read_form()
            output = _simulate_system_script(vm, form.get("script", ""))
            self._record("POST", path, 200)
            self._send(200, {"value": [{"code": "ComponentStatus/StdOut/succeeded", "message": output}]})
            return
        if len(parts) == 5 and parts[:2] == ["arm", "vms"] and parts[3] == "extensions":
            vm = parts[2]
            if self._bearer() != DEPLOY_TOKEN:
                self._record("POST", path, 401)
                self._send(401, {"error": "unauthorized"})
                return
            if vm not in VMS:
                self._record("POST", path, 404)
                self._send(404, {"error": "virtual machine not found"})
                return
            form = self._read_form()
            output = _simulate_system_script(vm, form.get("commandToExecute", ""))
            self._record("POST", path, 200)
            self._send(
                200,
                {
                    "name": parts[4],
                    "properties": {"provisioningState": "Succeeded", "output": output},
                },
            )
            return
        self._record("POST", path, 404)
        self._send(404, {"error": "not found"})

    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        if path == "/health":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        if path in ("/", "/index.html"):
            self._send(200, self._home(), "text/html; charset=utf-8")
            return
        if path == "/metadata/identity/oauth2/token":
            if self.headers.get("Metadata", "").lower() != "true":
                self._record("GET", path, 400)
                self._send(400, "Required metadata header not specified\n", "text/plain; charset=utf-8")
                return
            resource = (params.get("resource") or [""])[0].lower()
            if "vault.azure.net" in resource:
                token = KV_TOKEN
            elif "management.azure.com" in resource or "management.core.windows.net" in resource:
                token = VM_TOKEN
            else:
                self._record("GET", path, 400)
                self._send(400, "invalid_resource\n", "text/plain; charset=utf-8")
                return
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "access_token": token,
                    "client_id": "9f1c2b4a-7e6d-4c1b-9a21-web01msi0001",
                    "expires_on": "1796601600",
                    "resource": (params.get("resource") or [""])[0],
                    "token_type": "Bearer",
                },
            )
            return
        if path == "/keyvault/secrets":
            if self._bearer() != KV_TOKEN:
                self._record("GET", path, 401)
                self._send(401, {"error": {"code": "Unauthorized"}})
                return
            self._record("GET", path, 200)
            self._send(
                200,
                {
                    "value": [
                        {"id": f"https://kv-mizanpay-app.vault.azure.net/secrets/{name}", "attributes": {"enabled": True}}
                        for name in sorted(SECRETS)
                    ]
                },
            )
            return
        if path.startswith("/keyvault/secrets/"):
            if self._bearer() != KV_TOKEN:
                self._record("GET", path, 401)
                self._send(401, {"error": {"code": "Unauthorized"}})
                return
            name = path.split("/keyvault/secrets/", 1)[1].strip("/")
            value = SECRETS.get(name)
            self._record("GET", path, 200 if value is not None else 404)
            if value is None:
                self._send(404, {"error": {"code": "SecretNotFound"}})
            else:
                self._send(200, {"id": f"https://kv-mizanpay-app.vault.azure.net/secrets/{name}", "value": value})
            return
        if path == "/logs/incident":
            self._send(200, "\n".join(INCIDENT_LOG) + "\n", "text/plain; charset=utf-8")
            return
        if path == "/logs":
            self._send(200, "\n".join(INCIDENT_LOG + LIVE_LOG) + "\n", "text/plain; charset=utf-8")
            return
        self._record("GET", path, 404)
        self._send(404, {"error": "not found"})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
