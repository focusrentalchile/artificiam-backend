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


def test_post_write_accepts_optional_meta_fields():
    from app.schemas.post import PostCreate

    post = PostCreate(
        title="IA para pymes",
        body="<p>Contenido suficiente</p>",
        keywords="ia, pymes",
        meta_title="  Título SEO  ",
        meta_description="  Descripción SEO  ",
    )
    assert post.meta_title == "Título SEO"
    assert post.meta_description == "Descripción SEO"


def test_post_write_blank_meta_becomes_none():
    from app.schemas.post import PostCreate

    post = PostCreate(title="IA para pymes", body="<p>Contenido suficiente</p>", meta_title="  ", meta_description="")
    assert post.meta_title is None
    assert post.meta_description is None
