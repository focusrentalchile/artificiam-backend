import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import ContactRequest, Product, ProductFeature, Role, User
from tests.conftest import ADMIN_EMAIL


def test_auto_increment_ids_are_assigned(session):
    first = Product(name="A", slug="a", tagline="t", description="d")
    second = Product(name="B", slug="b", tagline="t", description="d")
    session.add_all([first, second])
    session.commit()
    assert second.product_id == first.product_id + 1


def test_role_with_users_cannot_be_deleted(session):
    role = session.scalar(select(Role).where(Role.code == "admin"))
    session.delete(role)
    with pytest.raises(IntegrityError):
        session.commit()


def test_user_email_is_unique(session):
    role = session.scalar(select(Role).where(Role.code == "editor"))
    session.add(User(full_name="Dup", email=ADMIN_EMAIL, password_hash="x", role=role))
    with pytest.raises(IntegrityError):
        session.commit()


def test_deleting_product_cascades_to_features(session):
    product = Product(
        name="TuComité",
        slug="tucomite",
        tagline="t",
        description="d",
        features=[ProductFeature(title="Actas", description="Actas digitales")],
    )
    session.add(product)
    session.commit()

    session.delete(product)
    session.commit()

    assert session.scalars(select(ProductFeature)).all() == []


def test_deleting_assigned_user_sets_contact_request_assignee_to_null(session):
    role = session.scalar(select(Role).where(Role.code == "editor"))
    seller = User(full_name="Seller", email="seller@test.com", password_hash="x", role=role)
    request = ContactRequest(full_name="Lead", email="l@x.com", message="m", assigned_user=seller)
    session.add_all([seller, request])
    session.commit()

    session.delete(seller)
    session.commit()
    session.refresh(request)

    assert request.assigned_user_id is None
