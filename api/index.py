"""Vercel WSGI entry point for the password-protected, offline demo."""
import base64
from functools import lru_cache
import json
import os
from types import SimpleNamespace
from urllib.parse import parse_qs

from hosted import fingerprint
from postgres_store import PostgresWorkspace
from pythonanywhere_wsgi import make_wsgi_application

ROUTES = frozenset({
    "/", "/healthz", "/api/health", "/api/service-register", "/api/aggregates",
    "/api/officer/cases", "/api/officer/login", "/api/officer/update",
    "/api/track", "/api/cases", "/api/interpret", "/api/chat",
})


@lru_cache(maxsize=1)
def configured_app():
    access = os.environ["DEMO_ACCESS_PASSWORD"]
    officer = os.environ["DEMO_OFFICER_PASSWORD"]
    signing_key = bytes.fromhex(os.environ["BAUCHI_SIGNING_KEY"])
    if min(len(access), len(officer)) < 16 or access == officer or len(signing_key) != 32:
        raise ValueError("Invalid private demo configuration")
    workspace = PostgresWorkspace(os.environ["DATABASE_URL"], officer, signing_key)
    encoded = base64.b64encode(("demo:" + access).encode()).decode("ascii")
    return make_wsgi_application(SimpleNamespace(workspace=workspace, expected_auth=fingerprint("Basic " + encoded)))


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    if path in ("/api/index", "/api"):
        values = parse_qs(environ.get("QUERY_STRING", "")).get("bauchi_path", [])
        path = values[0] if len(values) == 1 else ""
    if path not in ROUTES:
        return error(start_response, "404 Not Found", "Route not found")
    try:
        dispatch = configured_app()
        return dispatch({**environ, "PATH_INFO": path}, start_response)
    except Exception as exc:
        # Never log connection strings, request bodies or credentials.
        print("Bauchi Vercel request unavailable:", type(exc).__name__, flush=True)
        return error(start_response, "503 Service Unavailable", "Demo configuration or database is unavailable.")


def error(start_response, status, message):
    body = json.dumps({"error": message}).encode()
    start_response(status, [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                            ("Content-Length", str(len(body)))])
    return [body]
