"""Notifies the team by email when a visitor submits the contact form."""

from __future__ import annotations

import logging
import smtplib
import ssl
from dataclasses import dataclass
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr
from html import escape
from importlib import resources
from typing import Protocol

from app.core.config import Settings
from app.models import ContactRequest

logger = logging.getLogger(__name__)

_LOGO_CID = "artificiam-logo"
_LOGO_RESOURCE = "email-header-logo.png"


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


def _consent_label(notice: ContactRequestNotice) -> str:
    consent_at = notice.privacy_consent_at
    if consent_at:
        return f"Sí ({consent_at:%Y-%m-%d %H:%M} UTC)"
    return "No"


def _plain_text_body(notice: ContactRequestNotice) -> str:
    return "\n".join(
        [
            "Llegó una nueva solicitud desde el formulario de contacto de artificiam.com.",
            "",
            f"Nombre: {notice.full_name}",
            f"Empresa: {notice.company_name or '—'}",
            f"Correo: {notice.email}",
            f"Teléfono: {notice.phone or '—'}",
            f"Idioma del sitio: {notice.locale}",
            f"Autoriza tratamiento de datos (Ley 19.628): {_consent_label(notice)}",
            "",
            "¿Qué le gustaría mejorar?",
            notice.message,
            "",
            f"Solicitud N° {notice.contact_request_id}. Responde este correo para escribirle.",
        ]
    )


def _html_body(notice: ContactRequestNotice) -> str:
    full_name = escape(notice.full_name)
    company = escape(notice.company_name or "—")
    email = escape(notice.email)
    phone = escape(notice.phone or "—")
    locale = escape(notice.locale)
    consent = escape(_consent_label(notice))
    message = escape(notice.message).replace("\n", "<br>")
    request_id = notice.contact_request_id

    rows = [
        ("Nombre", full_name),
        ("Empresa", company),
        ("Correo", f'<a href="mailto:{email}" style="color:#56f0c0;text-decoration:none;">{email}</a>'),
        ("Teléfono", phone),
        ("Idioma del sitio", locale),
        ("Autoriza tratamiento de datos (Ley 19.628)", consent),
    ]
    detail_rows = "".join(
        (
            "<tr>"
            f'<td style="padding:10px 0;border-bottom:1px solid #ece8f6;color:#6b6578;font-size:13px;width:42%;vertical-align:top;">{label}</td>'
            f'<td style="padding:10px 0;border-bottom:1px solid #ece8f6;color:#181818;font-size:14px;font-weight:600;">{value}</td>'
            "</tr>"
        )
        for label, value in rows
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Nueva solicitud de diagnóstico</title>
</head>
<body style="margin:0;padding:0;background:#f7f5fb;font-family:Segoe UI,Roboto,Helvetica,Arial,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f5fb;padding:28px 12px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:16px;overflow:hidden;border:1px solid #e8e2f4;">
          <tr>
            <td style="padding:0;background:#1a1038;text-align:center;">
              <img src="cid:{_LOGO_CID}" alt="Artificiam" width="600" style="display:block;width:100%;max-width:600px;height:auto;border:0;">
            </td>
          </tr>
          <tr>
            <td style="padding:28px 32px 8px;">
              <p style="margin:0 0 6px;color:#56f0c0;font-size:12px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;">Nuevo contacto</p>
              <h1 style="margin:0 0 12px;color:#1a1038;font-size:22px;line-height:1.3;font-weight:700;">Solicitud de diagnóstico</h1>
              <p style="margin:0 0 20px;color:#3e3e3c;font-size:15px;line-height:1.55;">
                Llegó una nueva solicitud desde el formulario de <a href="https://artificiam.com" style="color:#432cb4;text-decoration:none;font-weight:600;">artificiam.com</a>.
              </p>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{detail_rows}</table>
            </td>
          </tr>
          <tr>
            <td style="padding:8px 32px 28px;">
              <p style="margin:16px 0 8px;color:#1a1038;font-size:13px;font-weight:700;letter-spacing:0.04em;text-transform:uppercase;">¿Qué le gustaría mejorar?</p>
              <div style="background:#f7f5fb;border:1px solid #ece8f6;border-radius:12px;padding:16px 18px;color:#181818;font-size:15px;line-height:1.6;">{message}</div>
              <p style="margin:20px 0 0;color:#6b6578;font-size:13px;line-height:1.5;">
                Solicitud N° {request_id}. Responde este correo para escribirle a {full_name}.
              </p>
              <a href="mailto:{email}" style="display:inline-block;margin-top:18px;background:#1a1038;color:#ffffff;text-decoration:none;font-weight:700;font-size:14px;padding:12px 20px;border-radius:999px;">Responder al visitante</a>
            </td>
          </tr>
          <tr>
            <td style="background:#110929;padding:18px 32px;text-align:center;">
              <p style="margin:0;color:#b7a8f0;font-size:12px;line-height:1.5;">Artificiam · Inteligencia artificial aplicada al negocio</p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""



def build_notification_email(
    notice: ContactRequestNotice, sender: str, recipients: list[str]
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = f"Nueva solicitud de diagnóstico: {notice.full_name}"
    message["From"] = sender
    message["To"] = ", ".join(recipients)
    message["Reply-To"] = formataddr((notice.full_name, notice.email))
    message.set_content(_plain_text_body(notice))
    message.add_alternative(_html_body(notice), subtype="html")
    html_part = message.get_payload()[-1]
    logo = resources.files("app.assets.email").joinpath(_LOGO_RESOURCE).read_bytes()
    html_part.add_related(
        logo,
        maintype="image",
        subtype="png",
        cid=_LOGO_CID,
        filename=_LOGO_RESOURCE,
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
