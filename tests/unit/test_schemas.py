import pytest
from pydantic import ValidationError

from app.domain.enums import Locale
from app.schemas.contact_request import ContactRequestCreate


def test_contact_request_strips_and_nulls_blank_optional_fields():
    data = ContactRequestCreate(
        full_name="  Ana Pérez ",
        company_name="   ",
        email="ana@example.com",
        phone="",
        message="  Automatizar facturas  ",
        privacy_consent=True,
    )
    assert data.full_name == "Ana Pérez"
    assert data.company_name is None
    assert data.phone is None
    assert data.message == "Automatizar facturas"
    assert data.locale is Locale.ES


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"full_name": "   "},
        {"message": ""},
        {"locale": "fr"},
        {"privacy_consent": False},
    ],
)
def test_contact_request_rejects_invalid_input(overrides):
    payload = {
        "full_name": "Ana",
        "email": "ana@example.com",
        "message": "Hola equipo",
        "privacy_consent": True,
    }
    with pytest.raises(ValidationError):
        ContactRequestCreate(**{**payload, **overrides})


def test_contact_request_requires_the_consent_field():
    with pytest.raises(ValidationError):
        ContactRequestCreate(full_name="Ana", email="ana@example.com", message="Hola equipo")
