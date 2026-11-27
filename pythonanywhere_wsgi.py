"""WSGI adapter for PythonAnywhere's free tier and persistent home storage."""
import base64
from email.message import Message
from http import HTTPStatus
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

from hosted import HostedHandler, fingerprint
from server import Workspace


class WsgiHandler(HostedHandler):
    def __init__(self, environ, server):
        self.server = server
        self.path = environ.get("PATH_INFO") or "/"
        self.client_address = (environ.get("REMOTE_ADDR", ""), 0)
        self.rfile = environ["wsgi.input"]
        self.wfile = BytesIO()
        # The WSGI gateway owns socket timeouts and response framing.
        self.connection = SimpleNamespace(settimeout=lambda _: None)
        self.headers = Message()
        for key, value in environ.items():
            if key.startswith("HTTP_"):
                self.headers[key[5:].replace("_", "-")] = value
            elif key in ("CONTENT_TYPE", "CONTENT_LENGTH") and value:
                self.headers[key.replace("_", "-")] = value
        self.status = HTTPStatus.INTERNAL_SERVER_ERROR
        self.response_headers = []

    def send_response(self, code):
        self.status = HTTPStatus(code)

    def send_header(self, key, value):
        self.response_headers.append((key, value))

    def end_headers(self):
        pass


def make_application(config_path):
    config_path = Path(config_path).expanduser().resolve()
    if config_path.stat().st_mode & 0o077:
        raise ValueError("Protect the demo configuration with chmod 600.")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    access = config["access_password"]
    officer = config["officer_password"]
    if min(len(access), len(officer)) < 16 or access == officer:
        raise ValueError("Configure two distinct demo passwords of at least 16 characters.")
    workspace = Workspace(config_path.parent / "cases.sqlite", officer, provider=None, budget=0, secure=True)
    encoded = base64.b64encode(("demo:" + access).encode("utf-8")).decode("ascii")
    server = SimpleNamespace(workspace=workspace, expected_auth=fingerprint("Basic " + encoded))

    return make_wsgi_application(server)


def make_wsgi_application(server):
    def application(environ, start_response):
        handler = WsgiHandler(environ, server)
        method = environ["REQUEST_METHOD"]
        if method == "GET":
            handler.do_GET()
        elif method == "POST":
            handler.do_POST()
        else:
            handler.send_header("Allow", "GET, POST")
            handler.send(405, {"error": "Method not allowed"})
        code = handler.status
        start_response(f"{code.value} {code.phrase}", handler.response_headers)
        return [handler.wfile.getvalue()]

    return application
