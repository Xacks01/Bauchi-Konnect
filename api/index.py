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


class ConfigurationError(Exception):
    """Public, value-free setup guidance."""


def required_setting(name):
    value = os.environ.get(name, '')
    if not value:
        raise ConfigurationError(name + ' is missing from this deployment.')
    return value


@lru_cache(maxsize=1)
def configured_app():
    access = required_setting("DEMO_ACCESS_PASSWORD")
    officer = required_setting("DEMO_OFFICER_PASSWORD")
    for name, password in (("DEMO_ACCESS_PASSWORD", access), ("DEMO_OFFICER_PASSWORD", officer)):
        if len(password) < 16:
            raise ConfigurationError(name + " must have at least 16 characters.")
    if access == officer:
        raise ConfigurationError("The reviewer and officer passwords must be different.")
    try:
        signing_key = bytes.fromhex(required_setting("BAUCHI_SIGNING_KEY"))
    except ValueError:
        signing_key = b""
    if len(signing_key) != 32:
        raise ConfigurationError("BAUCHI_SIGNING_KEY must contain 64 hexadecimal characters. Paste the command output into Vercel.")
    workspace = PostgresWorkspace(required_setting("DATABASE_URL"), officer, signing_key)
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
    except ConfigurationError as exc:
        print("Bauchi Vercel configuration:", str(exc), flush=True)
        return error(start_response, "503 Service Unavailable", str(exc))
    except Exception as exc:
        # Never log connection strings, request bodies or credentials.
        print("Bauchi Vercel request unavailable:", type(exc).__name__, flush=True)
        return error(start_response, "503 Service Unavailable", "Demo configuration or database is unavailable.")


def error(start_response, status, message):
    body = json.dumps({"error": message}).encode()
    start_response(status, [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                            ("Content-Length", str(len(body)))])
    return [body]
