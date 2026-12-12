from app.core.security import PasswordHasher
from app.db.seed import seed_database
from app.models import LegalDocument, Role
from app.schemas.post import PostCreate, PostUpdate
from app.schemas.product import ProductCreate, ProductFeatureInput, ProductUpdate
from app.schemas.user import UserCreate
from app.services.post_service import PostService
from app.services.product_service import ProductService
from app.services.user_service import UserService
from tests.conftest import ADMIN_EMAIL


def test_posts_with_same_title_get_unique_slugs(uow):
    author = uow.users.get_by_email(ADMIN_EMAIL)
    service = PostService(uow)
    payload = PostCreate(title="Cómo automatizar facturas", body="<p>Contenido</p>")
    first = service.create(payload, author.user_id)
    second = service.create(payload, author.user_id)
    assert first.slug == "como-automatizar-facturas"
    assert second.slug == "como-automatizar-facturas-2"


def test_renaming_a_post_regenerates_its_slug_but_keeping_the_title_does_not(uow):
    author = uow.users.get_by_email(ADMIN_EMAIL)
    service = PostService(uow)
    post = service.create(PostCreate(title="Primer título", body="<p>a</p>"), author.user_id)

    same = service.update(post.post_id, PostUpdate(title="Primer título", body="<p>b</p>"))
    assert same.slug == "primer-titulo"

    renamed = service.update(post.post_id, PostUpdate(title="Otro título", body="<p>b</p>"))
    assert renamed.slug == "otro-titulo"


def test_updating_product_features_replaces_the_list(uow):
    service = ProductService(uow)
    product = service.create(
        ProductCreate(
            name="TuComité",
            tagline="Gestión de comités",
            description="Plataforma",
            features=[ProductFeatureInput(title="Actas", description="Actas digitales")],
        )
    )
    updated = service.update(
        product.product_id,
        ProductUpdate(
            features=[
                ProductFeatureInput(
                    title="Votaciones", description="Votación online", sort_order=1
                ),
                ProductFeatureInput(title="Agenda", description="Citaciones", sort_order=0),
            ]
        ),
    )
    assert [feature.title for feature in updated.features] == ["Agenda", "Votaciones"]


def test_created_user_password_is_hashed(uow):
    user = UserService(uow, PasswordHasher(rounds=4)).create(
        UserCreate(full_name="Nuevo", email="NUEVO@test.com", password="Password123")
    )
    assert user.email == "nuevo@test.com"
    assert user.password_hash != "Password123"
    assert user.role.code == "editor"


def test_seed_is_idempotent(session, settings):
    seed_database(session, settings)
    seed_database(session, settings)
    assert session.query(Role).count() == 2
    assert session.query(LegalDocument).count() == 2
