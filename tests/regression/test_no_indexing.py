"""The API must never be indexed by search engines nor expose its docs in production."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_every_response_carries_noindex_header(client):
    for path in ("/health", "/api/v1/public/products", "/api/v1/auth/me"):
        assert client.get(path).headers["X-Robots-Tag"].startswith("noindex, nofollow")


def test_robots_txt_disallows_everything(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response.text == "User-agent: *\nDisallow: /\n"


def test_docs_are_hidden_in_production(settings, session_factory):
    production = settings.model_copy(update={"environment": "production"})
    with TestClient(create_app(production, session_factory)) as client:
        for path in ("/docs", "/redoc", "/openapi.json"):
            assert client.get(path).status_code == 404
