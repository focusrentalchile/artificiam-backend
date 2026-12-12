import smtplib
from datetime import datetime
from email.message import EmailMessage

import pytest

from app.core.config import Settings
from app.services import contact_notifier
from app.services.contact_notifier import (
    ContactRequestNotice,
    LoggingContactNotifier,
    SmtpContactNotifier,
    build_contact_notifier,
    build_notification_email,
)

RECIPIENTS = ["Javier@artificiam.com", "Ricardo@artificiam.com", "Focusrentalchile@gmail.com"]

notice = ContactRequestNotice(
    contact_request_id=7,
    full_name="María González",
    company_name=None,
    email="maria@ferreteria.cl",
    phone="+56 9 1111 2222",
    message="Recibimos pedidos por WhatsApp.",
    locale="es",
    privacy_consent_at=datetime(2026, 12, 7, 4, 30),
)


def smtp_settings(**overrides) -> Settings:
    return Settings(
        _env_file=None,
        smtp_host="smtp.example.com",
        smtp_username="bot@artificiam.com",
        smtp_password="secret",
        **overrides,
    )


class FakeSmtp:
    instances: list["FakeSmtp"] = []

    def __init__(self, host, port, timeout=None, context=None):
        self.host, self.port = host, port
        self.calls: list[str] = []
        self.sent = []
        FakeSmtp.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starttls(self, context=None):
        self.calls.append("starttls")

    def login(self, username, password):
        self.calls.append(f"login:{username}")

    def send_message(self, message):
        self.sent.append(message)


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch):
    FakeSmtp.instances = []
    monkeypatch.setattr(contact_notifier.smtplib, "SMTP", FakeSmtp)
    monkeypatch.setattr(contact_notifier.smtplib, "SMTP_SSL", FakeSmtp)


def test_default_recipients_are_the_three_team_inboxes():
    assert Settings(_env_file=None).contact_notification_recipients == RECIPIENTS


def _html_part(email: EmailMessage) -> str:
    for part in email.walk():
        if part.get_content_type() == "text/html":
            return part.get_content()
    raise AssertionError("missing html part")


def _plain_part(email: EmailMessage) -> str:
    for part in email.walk():
        if part.get_content_type() == "text/plain":
            return part.get_content()
    raise AssertionError("missing plain part")


def test_email_lists_every_field_and_replies_to_the_visitor():
    email = build_notification_email(notice, "Artificiam <no-reply@artificiam.com>", RECIPIENTS)

    assert email["To"] == ", ".join(RECIPIENTS)
    assert email["Reply-To"].addresses[0].addr_spec == "maria@ferreteria.cl"
    assert "María González" in email["Subject"]
    plain = _plain_part(email)
    html = _html_part(email)
    for expected in ("Empresa: —", "+56 9 1111 2222", "Recibimos pedidos por WhatsApp.", "Sí (07-12-2026 04:30 UTC)"):
        assert expected in plain
    assert 'cid:artificiam-logo' in html
    assert "Artificiam" in html
    assert "maria@ferreteria.cl" in html
    assert "Recibimos pedidos por WhatsApp." in html
    assert any(part.get_content_type() == "image/png" for part in email.walk())
    

def test_smtp_notifier_sends_with_starttls_and_login():
    SmtpContactNotifier(smtp_settings()).notify(notice)

    (client,) = FakeSmtp.instances
    assert (client.host, client.port) == ("smtp.example.com", 587)
    assert client.calls == ["starttls", "login:bot@artificiam.com"]
    assert client.sent[0]["To"] == ", ".join(RECIPIENTS)


def test_smtp_notifier_supports_implicit_ssl_without_starttls():
    SmtpContactNotifier(smtp_settings(smtp_security="ssl", smtp_port=465)).notify(notice)
    assert FakeSmtp.instances[0].calls == ["login:bot@artificiam.com"]


def test_smtp_failure_is_logged_and_never_raised(monkeypatch, caplog):
    def broken(self, message):
        raise smtplib.SMTPAuthenticationError(535, b"bad credentials")

    monkeypatch.setattr(FakeSmtp, "send_message", broken)
    SmtpContactNotifier(smtp_settings()).notify(notice)
    assert "Could not email contact request 7" in caplog.text


def test_without_smtp_host_requests_are_only_logged():
    without_smtp = Settings(_env_file=None, smtp_host=None)
    assert isinstance(build_contact_notifier(without_smtp), LoggingContactNotifier)
    assert isinstance(build_contact_notifier(smtp_settings()), SmtpContactNotifier)
