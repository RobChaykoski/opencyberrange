#!/usr/bin/env python3
"""Trailline - Anonymous Kubelet API to Cluster Secret Exposure.

A deliberately vulnerable, dependency-free practice target that simulates an
unauthenticated kubelet API (port 10250 in production), a pod run endpoint, a
small Kubernetes API surface for secrets, and pod log access.

The learner enumerates pods without credentials, runs a command inside a pod,
steals a service-account token, and reads a payments secret. All command output
is simulated in-process and fixed to fictional training data.
"""

from __future__ import annotations

import json
import os
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{kubelet_flag_not_set}")

PODS = [
    {
        "namespace": "kyc",
        "name": "kyc-docs-5c45b567b7-klvf9",
        "container": "kyc",
        "serviceAccount": "kyc-docs",
        "node": "k8s02",
        "phase": "Running",
        "token": "sa-kyc-docs-8f1c2a",
    },
    {
        "namespace": "payments",
        "name": "mizanpay-api-6d9f7c8b5-x2k4",
        "container": "api",
        "serviceAccount": "mizanpay-api",
        "node": "k8s02",
        "phase": "Running",
        "token": "sa-mizanpay-api-4b7e9d",
    },
    {
        "namespace": "payments",
        "name": "settlement-engine-29943015-jrp7r",
        "container": "settle",
        "serviceAccount": "settlement",
        "node": "k8s02",
        "phase": "Running",
        "token": "sa-settlement-9d2a7c",
    },
]

TOKEN_SCOPES = {
    "sa-kyc-docs-8f1c2a": {"kyc"},
    "sa-mizanpay-api-4b7e9d": {"payments"},
    "sa-settlement-9d2a7c": {"payments"},
}

SECRETS = {
    "payments": {
        "settlement-ad": {
            "svc_settle_password": "Settle-Pass-2026!",
            "note": "domain payment service account",
        },
        "mizanpay-db": {
            "host": "10.10.1.30",
            "database": "mizanpay",
            "username": "mizanpay_app",
            "bank_key": FLAG,
        },
        "deployer-token": {
            "token": "kube-deployer-7a1f3c",
            "note": "payments deployer service account",
        },
    },
    "kyc": {
        "kyc-storage": {"bucket": "kyc-documents", "key": "synthetic-training-key"},
    },
}

POD_LOGS = {
    "settlement-engine-29943015-jrp7r": (
        "2026-12-06T23:01:02Z settle: loading bank keys from /keys\n"
        "2026-12-06T23:01:02Z settle: BANK_GATEWAY_KEY=bank-gw-key-7c1e4a\n"
        "2026-12-06T23:01:02Z settle: BANK_HSM_SIGNING_KEY=hsm-signing-key-9d2f\n"
        "2026-12-06T23:01:03Z settle: settlement batch complete\n"
    ),
    "mizanpay-api-6d9f7c8b5-x2k4": (
        "2026-12-06T19:14:53Z api: startup complete, listening on 8080\n"
        "2026-12-06T19:14:54Z api: payments database connected\n"
    ),
    "kyc-docs-5c45b567b7-klvf9": (
        "2026-12-06T19:16:16Z kyc: served /srv/kyc/CUS-100007/passport.txt\n"
    ),
}

INCIDENT_LOG = """\
2026-12-06 19:14:31 POST https://10.10.3.11:10250/run/payments/settlement-engine-29943015-jrp7r/settle?cmd=printenv 200 curl/7.88.1
2026-12-06 19:16:16 POST https://10.10.3.11:10250/run/kyc/kyc-docs-5c45b567b7-klvf9/kyc?cmd=cat%20/srv/kyc/CUS-100007/passport.txt 200 curl/7.88.1
2026-12-06 19:20:44 GET https://10.10.3.11:10250/pods 200 curl/7.88.1
2026-12-06 19:23:10 GET /api/v1/namespaces/payments/secrets 200 kubernetes-admin-token
2026-12-06 21:28:22 GET /api/v1/namespaces/payments/secrets/mizanpay-db 200 kubernetes-admin-token
2026-12-06 23:01:02 GET https://10.10.3.11:10250/logs/pods/payments_settlement-engine-29943015-jrp7r/0.log 200 curl/7.88.1
""".splitlines()

LIVE_LOG: list[str] = []


def _pod_for(namespace: str, name: str, container: str):
    for pod in PODS:
        if pod["namespace"] == namespace and pod["name"] == name and pod["container"] == container:
            return pod
    return None


def _simulate_pod_command(pod: dict, command: str) -> str:
    text = command.strip()
    lowered = text.lower()
    if lowered == "id":
        return "uid=10001(app) gid=10001(app) groups=10001(app)"
    if lowered == "hostname":
        return pod["name"]
    if lowered == "whoami":
        return "app"
    if lowered in ("ls /keys", "ls -la /keys"):
        return "bank_gateway.key\nhsm_signing.key\n"
    if lowered.startswith("cat /keys/"):
        return "synthetic training key material; not a real secret\n"
    if lowered == "cat /var/run/secrets/kubernetes.io/serviceaccount/token":
        return pod["token"]
    if lowered.startswith("cat /srv/kyc/"):
        return "CUS-100007 passport scan (synthetic training file)\n"
    if lowered == "env":
        if pod["serviceAccount"] == "mizanpay-api":
            return "PAYMENT_API_KEY=synthetic-api-key\nKYC_BUCKET=kyc-documents\n"
        if pod["serviceAccount"] == "settlement":
            return "SETTLEMENT_DB_PASSWORD=Settle-Pass-2026!\nSETTLEMENT_BANK_KEY=bank-gw-key-7c1e4a\n"
        return "KYC_STORAGE_BUCKET=kyc-documents\n"
    if lowered.startswith("cat /etc/passwd"):
        return "root:x:0:0:root:/root:/bin/sh\napp:x:10001:10001:app:/home/app:/bin/sh\n"
    return f"sh: 1: {text.split()[0] if text.split() else ''}: not found\n"


def _home() -> str:
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<title>k8s02 kubelet</title></head><body>"
        "<h1>k8s02 kubelet (training simulation)</h1>"
        "<ul><li><a href='/pods'>/pods</a></li>"
        "<li><a href='/logs/incident'>Incident-day kubelet audit log</a></li></ul>"
        "<p>Kubelet version v1.30.2. Anonymous authentication: enabled. "
        "Authorization mode: AlwaysAllow.</p>"
        "</body></html>"
    )


class Handler(BaseHTTPRequestHandler):
    server_version = "KubeletTraining/1.0"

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

    def _authorised_namespace(self):
        header = self.headers.get("Authorization", "")
        if not header.lower().startswith("bearer "):
            return None
        return TOKEN_SCOPES.get(header[7:].strip())

    def do_POST(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        parts = [part for part in parsed.path.split("/") if part]
        if len(parts) == 4 and parts[0] == "run":
            _, namespace, pod_name, container = parts
            pod = _pod_for(namespace, pod_name, container)
            if not pod:
                self._record("POST", parsed.path, 404)
                self._send(404, {"error": "pod not found"}, "application/json")
                return
            command = (params.get("cmd") or [""])[0]
            output = _simulate_pod_command(pod, command)
            self._record("POST", parsed.path, 200)
            self._send(200, output, "text/plain; charset=utf-8")
            return
        self._record("POST", parsed.path, 404)
        self._send(404, {"error": "not found"}, "application/json")

    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path == "/health":
            self._record("GET", path, 200)
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        if path in ("/", "/index.html"):
            self._send(200, _home(), "text/html; charset=utf-8")
            return
        if path == "/pods":
            listing = {
                "kind": "PodList",
                "items": [
                    {
                        "metadata": {"name": pod["name"], "namespace": pod["namespace"]},
                        "spec": {
                            "containers": [{"name": pod["container"]}],
                            "serviceAccountName": pod["serviceAccount"],
                            "nodeName": pod["node"],
                        },
                        "status": {"phase": pod["phase"]},
                    }
                    for pod in PODS
                ],
            }
            self._record("GET", path, 200)
            self._send(200, listing)
            return
        if path.startswith("/logs/pods/"):
            pod_name = path.split("/logs/pods/", 1)[1].strip("/").split("/")[0]
            log = POD_LOGS.get(pod_name)
            self._record("GET", path, 200 if log else 404)
            if log is None:
                self._send(404, {"error": "log not found"}, "application/json")
            else:
                self._send(200, log, "text/plain; charset=utf-8")
            return
        if path == "/logs/incident":
            self._send(200, "\n".join(INCIDENT_LOG) + "\n", "text/plain; charset=utf-8")
            return
        if path == "/logs":
            self._send(200, "\n".join(INCIDENT_LOG + LIVE_LOG) + "\n", "text/plain; charset=utf-8")
            return
        parts = [part for part in path.split("/") if part]
        if len(parts) >= 5 and parts[:3] == ["api", "v1", "namespaces"]:
            namespace = parts[3]
            if parts[4] == "secrets":
                scopes = self._authorised_namespace()
                if scopes is None:
                    self._record("GET", path, 401)
                    self._send(401, {"kind": "Status", "message": "Unauthorized"}, "application/json")
                    return
                if namespace not in scopes:
                    self._record("GET", path, 403)
                    self._send(403, {"kind": "Status", "message": "Forbidden"}, "application/json")
                    return
                namespace_secrets = SECRETS.get(namespace, {})
                if len(parts) == 5:
                    listing = {
                        "kind": "SecretList",
                        "items": [{"metadata": {"name": name, "namespace": namespace}} for name in sorted(namespace_secrets)],
                    }
                    self._record("GET", path, 200)
                    self._send(200, listing)
                    return
                if len(parts) == 6:
                    name = parts[5]
                    secret = namespace_secrets.get(name)
                    self._record("GET", path, 200 if secret else 404)
                    if secret is None:
                        self._send(404, {"kind": "Status", "message": "Not found"}, "application/json")
                    else:
                        self._send(200, {"kind": "Secret", "metadata": {"name": name, "namespace": namespace}, "data": secret})
                    return
        self._record("GET", path, 404)
        self._send(404, {"error": "not found"}, "application/json")


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
