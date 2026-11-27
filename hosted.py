"""Password-gated launcher for a single hosted synthetic demonstration."""
import base64
import hashlib
import hmac
import os
import secrets
from http.server import ThreadingHTTPServer
from pathlib import Path

from server import Handler, Workspace


def fingerprint(value):
    return hashlib.sha256(value.encode("utf-8")).digest()


class HostedHandler(Handler):
    def authorised(self):
        supplied = self.headers.get("Authorization", "")
        if hmac.compare_digest(fingerprint(supplied), self.server.expected_auth):
            return True
        # This response deliberately exposes no application, case or AI metadata.
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Bauchi Connect demo", charset="UTF-8"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def do_GET(self):
        if self.path == "/healthz":
            return self.send(200, {"status": "ok"})
        if self.authorised():
            super().do_GET()

    def do_POST(self):
        if self.authorised():
            super().do_POST()


def main():
    demo_password = os.environ.get("DEMO_ACCESS_PASSWORD", "")
    officer_password = os.environ.get("DEMO_OFFICER_PASSWORD", "")
    if (min(len(demo_password), len(officer_password)) < 16 or
            secrets.compare_digest(fingerprint(demo_password), fingerprint(officer_password))):
        raise SystemExit("Configure two distinct demo passwords of at least 16 characters.")
    database = Path(os.environ.get("DATABASE", "/var/data/demo.sqlite"))
    if not database.is_absolute() or not database.parent.is_dir():
        raise SystemExit("DATABASE must point to a file on the mounted persistent disk.")
    workspace = Workspace(database, officer_password, provider=None, budget=0, secure=True)
    credentials = base64.b64encode(("demo:" + demo_password).encode("utf-8")).decode("ascii")
    with ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), HostedHandler) as server:
        server.workspace = workspace
        server.expected_auth = fingerprint("Basic " + credentials)
        print("Bauchi Connect hosted synthetic demo is ready.", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
