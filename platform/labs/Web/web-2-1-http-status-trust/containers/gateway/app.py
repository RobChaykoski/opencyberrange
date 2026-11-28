"""Northwind API gateway for the status-code trust lab.

The proxy-facing behaviour is deliberately wrong in one place: /secret-panel
trusts a client-supplied X-Forwarded-For header instead of the connection. The
rest of the status codes are honest routing decisions, which is the lesson:
404 and 405 describe shape, 403 describes a policy decision.
"""

import os

from flask import Flask, Response, jsonify, request

FLAG = os.environ.get("LAB_FLAG", "OCR{st4tus_c0d3s_4r3_n0t_b0und4r13s}")

app = Flask(__name__)

INDEX = """Northwind API gateway
------------------------
Public status: ok

Internal users are served under /api/v1. The debug panel is restricted.
"""


@app.get("/")
def index() -> Response:
    return Response(INDEX, mimetype="text/plain")


@app.get("/secret-panel")
def secret_panel():
    forwarded = request.headers.get("X-Forwarded-For", "")
    # The defect: trusting a request header instead of the proxy connection.
    if not forwarded.startswith("127.0.0.1"):
        return Response("Forbidden\n", status=403, mimetype="text/plain")
    return Response(
        "Debug endpoint active at /api/v1/user\n", mimetype="text/plain"
    )


@app.route("/api/v1/user", methods=["GET", "POST", "PUT", "DELETE"])
def user_collection():
    if request.method != "GET":
        return Response("Method Not Allowed\n", status=405, mimetype="text/plain")
    # A collection route exists, but only members are addressable.
    return Response("Not Found\n", status=404, mimetype="text/plain")


@app.get("/api/v1/user/<int:user_id>")
def user_member(user_id: int):
    if user_id != 1:
        return Response("Not Found\n", status=404, mimetype="text/plain")
    return jsonify(
        {
            "id": 1,
            "username": "j.morrison",
            "role": "analyst",
            "note": "debug record left by the gateway migration",
            "flag": FLAG,
        }
    )


@app.route("/api/v1/admin", methods=["GET", "POST"])
def admin_decoy():
    # The decoy: no header or path variant opens this route.
    return Response("Forbidden\n", status=403, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
