#!/usr/bin/env python3
"""Create the Forgejo OIDC provider and application in Authentik.

Run on the Authentik host (reads AUTHENTIK_BOOTSTRAP_TOKEN from the
authentik-server-1 container) or anywhere with AUTHENTIK_TOKEN set:

    python3 authentik_oidc.py --hostname git.swocts.com

The provider reuses the authorization/invalidation flows and signing key of
the existing "OCR Health Dashboard" provider so the stack stays consistent.
"""

import argparse
import json
import os
import subprocess
import urllib.error
import urllib.request

TEMPLATE_PROVIDER = "OCR Health Dashboard"
PROVIDER_NAME = "Forgejo"
APP_SLUG = "forgejo"
PROVIDER_SLUG = "authentik"


def local_token() -> str:
    env = subprocess.check_output(
        [
            "docker",
            "inspect",
            "authentik-server-1",
            "--format",
            "{{range .Config.Env}}{{println .}}{{end}}",
        ],
        text=True,
    )
    for line in env.splitlines():
        if line.startswith("AUTHENTIK_BOOTSTRAP_TOKEN="):
            return line.split("=", 1)[1]
    raise SystemExit("AUTHENTIK_BOOTSTRAP_TOKEN not found in authentik-server-1")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hostname", default="git.swocts.com")
    ap.add_argument(
        "--authentik-url",
        default=os.environ.get("AUTHENTIK_URL", "http://127.0.0.1:9000"),
    )
    ap.add_argument(
        "--authentik-public-url",
        default=os.environ.get("AUTHENTIK_PUBLIC_URL", "https://sso.example.com"),
        help="Public Authentik base URL used for the OIDC issuer",
    )
    ap.add_argument("--token", default=os.environ.get("AUTHENTIK_TOKEN", ""))
    args = ap.parse_args()

    token = args.token or local_token()
    base = args.authentik_url.rstrip("/")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    def call(method: str, path: str, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            base + path, data=data, method=method, headers=headers
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode(errors="replace")

    providers = call("GET", "/api/v3/providers/oauth2/?page_size=100")[1]["results"]
    template = next(p for p in providers if p["name"] == TEMPLATE_PROVIDER)
    mine = [p for p in providers if p["name"] == PROVIDER_NAME]

    if mine:
        provider = mine[0]
    else:
        payload = {
            "name": PROVIDER_NAME,
            "authorization_flow": template["authorization_flow"],
            "invalidation_flow": template["invalidation_flow"],
            "signing_key": template["signing_key"],
            "client_type": "confidential",
            "grant_types": template.get(
                "grant_types", ["authorization_code", "refresh_token"]
            ),
            "property_mappings": template["property_mappings"],
            "sub_mode": "user_uuid",
            "redirect_uris": [
                {
                    "matching_mode": "strict",
                    "url": f"https://{args.hostname}/user/oauth2/{PROVIDER_SLUG}/callback",
                    "redirect_uri_type": "authorization",
                }
            ],
        }
        status, provider = call("POST", "/api/v3/providers/oauth2/", payload)
        if status not in (200, 201):
            raise SystemExit(f"provider create failed: {status} {provider}")

    apps = call("GET", "/api/v3/core/applications/?page_size=100")[1]["results"]
    if not any(a["slug"] == APP_SLUG for a in apps):
        status, app = call(
            "POST",
            "/api/v3/core/applications/",
            {
                "name": "Forgejo",
                "slug": APP_SLUG,
                "provider": provider["pk"],
                "meta_launch_url": f"https://{args.hostname}",
                "meta_description": "Private Git repositories, reviews, and issues",
            },
        )
        if status not in (200, 201):
            raise SystemExit(f"application create failed: {status} {app}")

    print(
        json.dumps(
            {
                "provider_pk": provider["pk"],
                "client_id": provider.get("client_id"),
                "client_secret": provider.get("client_secret"),
                "issuer": f"{args.authentik_public_url.rstrip('/')}/application/o/{APP_SLUG}/",
                "redirect_uri": f"https://{args.hostname}/user/oauth2/{PROVIDER_SLUG}/callback",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
