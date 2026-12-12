"""Shared helpers for the Directus setup scripts (stdlib only, no pip install needed).

Connection settings come from environment variables or from backend/.env:
    DIRECTUS_URL        default http://localhost:8055
    DIRECTUS_EMAIL      an ADMIN account used to run the scripts
    DIRECTUS_PASSWORD   its password
After 01_access.py has run, use the admin it created (see directus_setup/.credentials.txt).
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent


def load_env() -> None:
    """Read backend/.env into os.environ (real environment variables win)."""
    f = BACKEND / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
URL = os.environ.get("DIRECTUS_URL", "http://localhost:8055").rstrip("/")


def call(method: str, path: str, body=None, token: str | None = None):
    req = urllib.request.Request(
        URL + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} failed: {e.code} {e.read().decode()[:400]}")


def login(email: str | None = None, password: str | None = None) -> str:
    email = email or os.environ.get("DIRECTUS_EMAIL")
    password = password or os.environ.get("DIRECTUS_PASSWORD")
    if not email or not password:
        raise SystemExit("Set DIRECTUS_EMAIL and DIRECTUS_PASSWORD (an admin account) in the environment or backend/.env")
    return call("POST", "/auth/login", {"email": email, "password": password})["data"]["access_token"]


def q(**params) -> str:
    """Build a query string; dict/list values are sent as JSON."""
    return "?" + urllib.parse.urlencode({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in params.items()})
