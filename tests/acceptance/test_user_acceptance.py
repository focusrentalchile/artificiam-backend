"""User Acceptance Tests (UAT): business acceptance criteria written as Given / When / Then.

Each test name maps to an acceptance criterion agreed with the business.
"""

from tests.conftest import EDITOR_EMAIL, EDITOR_PASSWORD


class TestVisitorRequestsDiagnosis:
    """AC-01 As a website visitor I want to request a free diagnosis so the team contacts me."""

    def test_visitor_submits_form_and_team_sees_it_as_new(self, client, editor_headers, notifier):
        # Given a visitor on the website without an account
        payload = {
            "full_name": "Pedro Soto",
            "email": "pedro@empresa.cl",
            "phone": "+56 9 1234 5678",
            "message": "Queremos dejar de usar planillas para inventario.",
            "privacy_consent": True,
        }
        # When the visitor submits the contact form
        response = client.post("/api/v1/contact-requests", json=payload)
        # Then the request is accepted
        assert response.status_code == 201
        # And the team sees it in the back-office as a new lead
        items = client.get("/api/v1/contact-requests", headers=editor_headers).json()["items"]
        assert items[0]["full_name"] == "Pedro Soto"
        assert items[0]["status"] == "new"
        # And the team is notified by email
        assert [notice.full_name for notice in notifier.notices] == ["Pedro Soto"]

    def test_visitor_cannot_read_other_requests(self, client):
        # Given an anonymous visitor
        # When they try to list contact requests
        response = client.get("/api/v1/contact-requests")
        # Then access is denied
        assert response.status_code == 401


class TestEditorialWorkflow:
    """AC-02 As an editor I want my article online as soon as I save it, without risky HTML."""

    def test_saved_article_is_visible_to_visitors_with_formatting(self, client, editor_headers):
        # Given an editor writing an article with formatting and a malicious snippet
        payload = {
            "title": "Guía de automatización",
            "body": "<p><strong>Primeros pasos</strong></p><img src=x onerror=alert(1)>",
            "keywords": "automatización, pymes",
        }
        # When the editor saves it
        response = client.post("/api/v1/posts", json=payload, headers=editor_headers)
        assert response.status_code == 201
        # Then visitors can read it right away
        items = client.get("/api/v1/public/posts").json()["items"]
        assert items[0]["title"] == "Guía de automatización"
        # And the formatting is kept while the dangerous markup is removed
        assert items[0]["body"] == "<p><strong>Primeros pasos</strong></p>"
        assert items[0]["keywords"] == "automatización, pymes"

    def test_article_without_real_content_is_rejected(self, client, editor_headers):
        # Given an editor who left the editor empty
        payload = {"title": "Vacío", "body": "<p><br></p>"}
        # When they try to save
        response = client.post("/api/v1/posts", json=payload, headers=editor_headers)
        # Then the article is not saved
        assert response.status_code == 422
        assert client.get("/api/v1/public/posts").json()["total"] == 0


class TestSiteSettings:
    """AC-05 As an editor I want to maintain the terms, privacy policy and social networks."""

    def test_visitors_read_the_privacy_policy_written_in_the_admin(self, client, editor_headers):
        # Given an editor who writes the privacy policy
        client.put(
            "/api/v1/legal-documents/privacy",
            json={"title": "Política de privacidad", "body": "<p>Cuidamos tus datos.</p>"},
            headers=editor_headers,
        )
        # When a visitor opens it on the website
        document = client.get("/api/v1/public/legal-documents/privacy").json()
        # Then they read the same content
        assert document["body"] == "<p>Cuidamos tus datos.</p>"

    def test_social_networks_appear_in_the_chosen_order(self, client, editor_headers):
        # Given two social networks configured with an explicit order
        for network, order in (("youtube", 2), ("linkedin", 1)):
            client.post(
                "/api/v1/social-links",
                json={"network": network, "url": f"https://{network}.com/a", "sort_order": order},
                headers=editor_headers,
            )
        # When a visitor loads the footer
        links = client.get("/api/v1/public/social-links").json()
        # Then the networks are listed in that order
        assert [link["network"] for link in links] == ["linkedin", "youtube"]

    def test_anonymous_visitors_cannot_change_settings(self, client):
        # Given an anonymous visitor
        # When they try to change the terms
        response = client.put("/api/v1/legal-documents/terms", json={"title": "Hack", "body": ""})
        # Then access is denied
        assert response.status_code == 401


class TestAccessControl:
    """AC-03 Only administrators manage users; editors manage content."""

    def test_editor_cannot_manage_users(self, client, editor_headers):
        # Given a signed-in editor
        # When they open user management
        response = client.get("/api/v1/users", headers=editor_headers)
        # Then the action is forbidden
        assert response.status_code == 403

    def test_admin_can_manage_users(self, client, admin_headers):
        # Given a signed-in administrator
        # When they open user management
        response = client.get("/api/v1/users", headers=admin_headers)
        # Then they see every back-office user
        assert response.status_code == 200
        assert response.json()["total"] == 2

    def test_wrong_password_never_grants_access(self, client):
        # Given an existing editor
        # When someone signs in with a wrong password
        response = client.post(
            "/api/v1/auth/login", json={"email": EDITOR_EMAIL, "password": EDITOR_PASSWORD + "x"}
        )
        # Then access is denied
        assert response.status_code == 401


class TestDashboard:
    """AC-04 As a manager I want a summary of leads and content on the dashboard."""

    def test_dashboard_reflects_new_leads(self, client, admin_headers):
        # Given two new contact requests
        for name in ("Uno", "Dos"):
            client.post(
                "/api/v1/contact-requests",
                json={
                    "full_name": name,
                    "email": f"{name}@x.com",
                    "message": "Necesito ayuda",
                    "privacy_consent": True,
                },
            )
        # When the manager opens the dashboard
        summary = client.get("/api/v1/dashboard/summary", headers=admin_headers).json()
        # Then both appear as new leads
        assert summary["contact_requests_new"] == 2
        assert summary["users_active"] == 2
