"""Notifies the team by email when a visitor submits the contact form."""

from __future__ import annotations

import logging
import smtplib
import ssl
from dataclasses import dataclass
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr
from typing import Protocol

from app.core.config import Settings
from app.models import ContactRequest

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ContactRequestNotice:
    """Detached snapshot of a contact request, safe to use after the DB session is closed."""

    contact_request_id: int
    full_name: str
    company_name: str | None
    email: str
    phone: str | None
    message: str
    locale: str
    privacy_consent_at: datetime | None

    @classmethod
    def from_model(cls, contact_request: ContactRequest) -> ContactRequestNotice:
        return cls(
            contact_request_id=contact_request.contact_request_id,
            full_name=contact_request.full_name,
            company_name=contact_request.company_name,
            email=contact_request.email,
            phone=contact_request.phone,
            message=contact_request.message,
            locale=str(contact_request.locale),
            privacy_consent_at=contact_request.privacy_consent_at,
        )


class ContactNotifier(Protocol):
    def notify(self, notice: ContactRequestNotice) -> None: ...


def build_notification_email(
    notice: ContactRequestNotice, sender: str, recipients: list[str]
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = f"Nueva solicitud de diagnóstico: {notice.full_name}"
    message["From"] = sender
    message["To"] = ", ".join(recipients)
    message["Reply-To"] = formataddr((notice.full_name, notice.email))
    consent_at = notice.privacy_consent_at
    consent = f"Sí ({consent_at:%Y-%m-%d %H:%M} UTC)" if consent_at else "No"
    message.set_content(
        "\n".join(
            [
                "Llegó una nueva solicitud desde el formulario de contacto de artificiam.com.",
                "",
                f"Nombre: {notice.full_name}",
                f"Empresa: {notice.company_name or '—'}",
                f"Correo: {notice.email}",
                f"Teléfono: {notice.phone or '—'}",
                f"Idioma del sitio: {notice.locale}",
                f"Autoriza tratamiento de datos (Ley 19.628): {consent}",
                "",
                "¿Qué le gustaría mejorar?",
                notice.message,
                "",
                f"Solicitud N° {notice.contact_request_id}. Responde este correo para escribirle.",
            ]
        )
    )
    return message


class SmtpContactNotifier:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def notify(self, notice: ContactRequestNotice) -> None:
        settings = self._settings
        recipients = settings.contact_notification_recipients
        email = build_notification_email(notice, settings.mail_from, recipients)
        try:
            self._send(email)
        except (smtplib.SMTPException, OSError):
            logger.exception(
                "Could not email contact request %s to %s", notice.contact_request_id, recipients
            )
            return
        logger.info("Contact request %s emailed to %s", notice.contact_request_id, recipients)

    def _send(self, email: EmailMessage) -> None:
        settings = self._settings
        context = ssl.create_default_context()
        timeout = settings.smtp_timeout_seconds
        if settings.smtp_security == "ssl":
            client = smtplib.SMTP_SSL(
                settings.smtp_host, settings.smtp_port, timeout=timeout, context=context
            )
        else:
            client = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=timeout)
        with client:
            if settings.smtp_security == "starttls":
                client.starttls(context=context)
            if settings.smtp_username:
                client.login(settings.smtp_username, settings.smtp_password or "")
            client.send_message(email)


class LoggingContactNotifier:
    """Used when SMTP is not configured: keeps the request flow working and leaves a trace."""

    def notify(self, notice: ContactRequestNotice) -> None:
        logger.warning(
            "SMTP_HOST is not configured; contact request %s was saved but not emailed",
            notice.contact_request_id,
        )


def build_contact_notifier(settings: Settings) -> ContactNotifier:
    if settings.smtp_host and settings.contact_notification_recipients:
        return SmtpContactNotifier(settings)
    return LoggingContactNotifier()
