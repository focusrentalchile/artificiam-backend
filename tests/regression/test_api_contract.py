"""Guards the public API surface consumed by the frontend and admin apps."""

import json
import os
import re
from pathlib import Path

from app.core.config import Settings

SNAPSHOT = Path(__file__).parent / "snapshots" / "api_routes.json"
KEBAB_SEGMENT = re.compile(r"^([a-z0-9]+(-[a-z0-9]+)*|\{[a-z_]+\})$")


def current_routes(client) -> dict[str, list[str]]:
    paths = client.app.openapi()["paths"]
    return {
        path: sorted(method.upper() for method in methods)
        for path, methods in sorted(paths.items())
    }


def test_routes_match_snapshot(client):
    routes = current_routes(client)
    if os.getenv("UPDATE_SNAPSHOTS") == "1":
        SNAPSHOT.parent.mkdir(exist_ok=True)
        SNAPSHOT.write_text(json.dumps(routes, indent=2) + "\n", encoding="utf-8")
    assert routes == json.loads(SNAPSHOT.read_text(encoding="utf-8")), (
        "API routes changed. If intentional, run: UPDATE_SNAPSHOTS=1 pytest tests/regression"
    )


def test_routes_are_english_kebab_case(client):
    for path in current_routes(client):
        for segment in filter(None, path.split("/")):
            assert KEBAB_SEGMENT.match(segment), f"Invalid route segment '{segment}' in {path}"


def test_default_port_is_7141():
    assert Settings(_env_file=None).port == 7141


def test_error_payload_shape_is_stable(client):
    body = client.get("/api/v1/auth/me").json()
    assert set(body) == {"detail", "error"}
    assert body["error"] == "AuthenticationError"
