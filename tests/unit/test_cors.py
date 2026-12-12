from app.core.cors import cors_origins_for
from app.domain.enums import AppEnvironment


def test_production_cors_is_https_allowlist_only():
    origins = cors_origins_for(AppEnvironment.PRODUCTION)
    assert "https://artificiam.com" in origins
    assert "https://www.artificiam.com" in origins
    assert "https://artificiam-frontend.web.app" in origins
    assert all(o.startswith("https://") for o in origins)
    assert "http://localhost:5173" not in origins
    assert "https://api.artificiam.com" not in origins


def test_development_cors_includes_local_frontends():
    origins = cors_origins_for("development")
    assert "http://localhost:5173" in origins
    assert "http://localhost:5174" in origins
    assert "https://artificiam.com" in origins


def test_unknown_environment_fails_closed_to_production():
    origins = cors_origins_for("staging-typo")
    assert origins == cors_origins_for(AppEnvironment.PRODUCTION)
