"""One test per bug that must never come back."""

from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD


def test_login_accepts_email_in_any_case(client):
    response = client.post(
        "/api/v1/auth/login", json={"email": ADMIN_EMAIL.upper(), "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200


def test_whitespace_only_message_is_rejected(client):
    response = client.post(
        "/api/v1/contact-requests",
        json={
            "full_name": "Ana",
            "email": "ana@example.com",
            "message": "     ",
            "privacy_consent": True,
        },
    )
    assert response.status_code == 422


def test_contact_request_email_is_stored_lowercase(client, admin_headers):
    client.post(
        "/api/v1/contact-requests",
        json={
            "full_name": "Ana",
            "email": "ANA@Example.COM",
            "message": "Hola equipo",
            "privacy_consent": True,
        },
    )
    items = client.get("/api/v1/contact-requests", headers=admin_headers).json()["items"]
    assert items[0]["email"] == "ana@example.com"


def test_contact_request_without_privacy_consent_is_rejected(client, notifier):
    response = client.post(
        "/api/v1/contact-requests",
        json={"full_name": "Ana", "email": "ana@example.com", "message": "Hola equipo"},
    )
    assert response.status_code == 422
    response = client.post(
        "/api/v1/contact-requests",
        json={
            "full_name": "Ana",
            "email": "ana@example.com",
            "message": "Hola equipo",
            "privacy_consent": False,
        },
    )
    assert response.status_code == 422
    assert notifier.notices == []


def test_unpublished_product_is_not_reachable_by_slug(client, admin_headers):
    client.post(
        "/api/v1/products",
        json={"name": "Oculto", "tagline": "t", "description": "d", "is_published": False},
        headers=admin_headers,
    )
    assert client.get("/api/v1/public/products/oculto").status_code == 404


def test_page_size_is_capped(client, admin_headers):
    response = client.get("/api/v1/contact-requests?page_size=1000", headers=admin_headers)
    assert response.status_code == 422
