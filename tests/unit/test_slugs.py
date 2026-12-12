import pytest

from app.core.text import slugify
from app.services.slug_generator import generate_unique_slug


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Automatización de procesos", "automatizacion-de-procesos"),
        ("  IA & Integraciones!! ", "ia-integraciones"),
        ("¿Qué es un ERP?", "que-es-un-erp"),
        ("!!!", "item"),
    ],
)
def test_slugify(source, expected):
    assert slugify(source) == expected


def test_slugify_respects_max_length_without_trailing_dash():
    assert slugify("abc def ghi", max_length=4) == "abc"


def test_generate_unique_slug_appends_incremental_suffix():
    taken = {"hello", "hello-2"}
    assert generate_unique_slug("Hello", taken.__contains__) == "hello-3"


def test_generate_unique_slug_returns_base_when_free():
    assert generate_unique_slug("Hello", lambda _: False) == "hello"
