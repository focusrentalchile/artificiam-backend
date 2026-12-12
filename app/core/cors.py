"""CORS allow-lists by deployment environment.

Origins are application security policy (versioned in code), not runtime secrets.
Add a host here when a new frontend must call the API.
"""

from __future__ import annotations

from app.domain.enums import AppEnvironment

_LOCAL_ORIGINS: tuple[str, ...] = (
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
)

_PRODUCTION_ORIGINS: tuple[str, ...] = (
    "https://artificiam.com",
    "https://www.artificiam.com",
    "https://artificiam-frontend.web.app",
    "https://admin.artificiam.com",
    "https://artificiam-admin.web.app",
)

_CORS_BY_ENVIRONMENT: dict[AppEnvironment, tuple[str, ...]] = {
    AppEnvironment.DEVELOPMENT: (*_LOCAL_ORIGINS, *_PRODUCTION_ORIGINS),
    AppEnvironment.TEST: _LOCAL_ORIGINS,
    AppEnvironment.PRODUCTION: _PRODUCTION_ORIGINS,
}


def resolve_environment(value: str) -> AppEnvironment:
    try:
        return AppEnvironment(value.strip().lower())
    except ValueError:
        return AppEnvironment.PRODUCTION


def cors_origins_for(environment: str | AppEnvironment) -> list[str]:
    env = environment if isinstance(environment, AppEnvironment) else resolve_environment(environment)
    return list(_CORS_BY_ENVIRONMENT[env])
