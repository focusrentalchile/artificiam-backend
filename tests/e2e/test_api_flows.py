"""End-to-end flows through the real HTTP layer, middleware, DI container and database."""

from tests.conftest import EDITOR_EMAIL, login


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_blog_flow_create_edit_delete(client, editor_headers):
    created = client.post(
        "/api/v1/posts",
        json={
            "title": "Integramos WhatsApp con facturación",
            "body": '<h2>Resultado</h2><p style="font-size: 1.25rem">Sin doble digitación.</p>'
            "<script>alert(1)</script>",
            "keywords": "whatsapp, facturación, WhatsApp",
        },
        headers=editor_headers,
    )
    assert created.status_code == 201
    post = created.json()
    assert post["author"]["full_name"] == "Test Editor"
    assert post["slug"] == "integramos-whatsapp-con-facturacion"
    assert "<script>" not in post["body"]
    assert 'style="font-size:1.25rem"' in post["body"]
    assert post["keywords"] == "whatsapp, facturación"

    public = client.get("/api/v1/public/posts").json()
    assert [item["slug"] for item in public["items"]] == [post["slug"]]
    assert public["items"][0]["summary"] == "Resultado Sin doble digitación."

    updated = client.put(
        f"/api/v1/posts/{post['post_id']}",
        json={"title": "WhatsApp y facturación", "body": "<p>Nuevo</p>", "keywords": ""},
        headers=editor_headers,
    ).json()
    assert updated["slug"] == "whatsapp-y-facturacion"
    assert (
        client.get("/api/v1/public/posts/whatsapp-y-facturacion").json()["body"] == "<p>Nuevo</p>"
    )

    assert (
        client.delete(f"/api/v1/posts/{post['post_id']}", headers=editor_headers).status_code == 204
    )
    assert client.get("/api/v1/public/posts").json()["total"] == 0


def test_site_settings_flow(client, editor_headers):
    saved = client.put(
        "/api/v1/legal-documents/terms",
        json={"title": "Términos de uso", "body": "<p onclick='x()'>Acepta las condiciones.</p>"},
        headers=editor_headers,
    )
    assert saved.status_code == 200
    public_terms = client.get("/api/v1/public/legal-documents/terms").json()
    assert public_terms["title"] == "Términos de uso"
    assert public_terms["body"] == "<p>Acepta las condiciones.</p>"
    assert client.get("/api/v1/public/legal-documents/privacy").json()["body"] == ""

    link = client.post(
        "/api/v1/social-links",
        json={"network": "instagram", "url": "https://instagram.com/artificiam"},
        headers=editor_headers,
    )
    assert link.status_code == 201
    duplicate = client.post(
        "/api/v1/social-links",
        json={"network": "instagram", "url": "https://instagram.com/otra"},
        headers=editor_headers,
    )
    assert duplicate.status_code == 409
    assert client.get("/api/v1/public/social-links").json() == [
        {"network": "instagram", "url": "https://instagram.com/artificiam"}
    ]

    link_id = link.json()["social_link_id"]
    assert (
        client.delete(f"/api/v1/social-links/{link_id}", headers=editor_headers).status_code == 204
    )
    assert client.get("/api/v1/public/social-links").json() == []


def test_contact_request_lifecycle(client, admin_headers, notifier):
    receipt = client.post(
        "/api/v1/contact-requests",
        json={
            "full_name": "María González",
            "company_name": "Ferretería Sur",
            "email": "maria@ferreteria.cl",
            "message": "Recibimos pedidos por WhatsApp y los copiamos a mano.",
            "locale": "es",
            "privacy_consent": True,
        },
    )
    assert receipt.status_code == 201
    contact_request_id = receipt.json()["contact_request_id"]
    assert [notice.contact_request_id for notice in notifier.notices] == [contact_request_id]
    assert notifier.notices[0].company_name == "Ferretería Sur"

    listing = client.get("/api/v1/contact-requests?status=new", headers=admin_headers).json()
    assert listing["total"] == 1
    assert listing["items"][0]["privacy_consent_at"] is not None

    me = client.get("/api/v1/auth/me", headers=admin_headers).json()
    updated = client.patch(
        f"/api/v1/contact-requests/{contact_request_id}",
        json={
            "status": "contacted",
            "assigned_user_id": me["user_id"],
            "internal_notes": "Llamar el lunes",
        },
        headers=admin_headers,
    ).json()
    assert updated["status"] == "contacted"
    assert updated["assigned_user"]["user_id"] == me["user_id"]

    summary = client.get("/api/v1/dashboard/summary", headers=admin_headers).json()
    assert summary["contact_requests_total"] == 1
    assert summary["contact_requests_new"] == 0


def test_product_catalog_flow(client, admin_headers):
    created = client.post(
        "/api/v1/products",
        json={
            "name": "TuComité",
            "tagline": "Gestión de comités paritarios",
            "description": "Plataforma para comités.",
            "website_url": "https://tucomite.cl",
            "is_published": True,
            "features": [{"title": "Actas", "description": "Actas digitales firmadas"}],
        },
        headers=admin_headers,
    )
    assert created.status_code == 201
    product = created.json()

    catalog = client.get("/api/v1/public/products").json()
    assert catalog[0]["slug"] == "tucomite"
    assert catalog[0]["features"][0]["title"] == "Actas"

    client.patch(
        f"/api/v1/products/{product['product_id']}",
        json={"is_published": False},
        headers=admin_headers,
    )
    assert client.get("/api/v1/public/products").json() == []


def test_user_management_flow(client, admin_headers):
    created = client.post(
        "/api/v1/users",
        json={
            "full_name": "Nuevo Editor",
            "email": "nuevo@test.com",
            "password": "Password123",
            "role_code": "editor",
        },
        headers=admin_headers,
    )
    assert created.status_code == 201

    new_headers = login(client, "nuevo@test.com", "Password123")
    assert client.get("/api/v1/auth/me", headers=new_headers).json()["role"]["code"] == "editor"

    client.patch(
        f"/api/v1/users/{created.json()['user_id']}",
        json={"is_active": False},
        headers=admin_headers,
    )
    response = client.post(
        "/api/v1/auth/login", json={"email": "nuevo@test.com", "password": "Password123"}
    )
    assert response.status_code == 401

    users = client.get("/api/v1/users?search=editor", headers=admin_headers).json()
    assert {user["email"] for user in users["items"]} >= {EDITOR_EMAIL}
