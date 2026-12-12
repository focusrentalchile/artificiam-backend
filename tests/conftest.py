from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.config import Settings
from app.core.security import PasswordHasher
from app.db.base import Base
from app.db.seed import seed_database
from app.db.session import build_session_factory
from app.domain.enums import RoleCode
from app.main import create_app
from app.models import Role, User
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.services.contact_notifier import ContactRequestNotice

SUITES = ("unit", "integration", "e2e", "regression", "acceptance")

ADMIN_EMAIL = "admin@test.com"
ADMIN_PASSWORD = "AdminPass123"
EDITOR_EMAIL = "editor@test.com"
EDITOR_PASSWORD = "EditorPass123"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        for suite in SUITES:
            if suite in item.path.parts:
                item.add_marker(getattr(pytest.mark, suite))


@pytest.fixture
def settings() -> Settings:
    return Settings(
        _env_file=None,
        environment="test",
        database_url="sqlite://",
        jwt_secret_key="test-secret-key-with-enough-length-1234",
        bcrypt_rounds=4,
        first_admin_email=ADMIN_EMAIL,
        first_admin_password=ADMIN_PASSWORD,
        first_admin_full_name="Test Admin",
    )


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _record) -> None:
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(engine: Engine, settings: Settings) -> sessionmaker[Session]:
    factory = build_session_factory(engine)
    with factory() as session:
        seed_database(session, settings)
        editor_role = session.query(Role).filter_by(code=RoleCode.EDITOR.value).one()
        session.add(
            User(
                full_name="Test Editor",
                email=EDITOR_EMAIL,
                password_hash=PasswordHasher(rounds=4).hash(EDITOR_PASSWORD),
                role=editor_role,
            )
        )
        session.commit()
    return factory


@pytest.fixture
def session(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    with session_factory() as session:
        yield session


@pytest.fixture
def uow(session_factory: sessionmaker[Session]) -> Iterator[SqlAlchemyUnitOfWork]:
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        yield uow


class RecordingNotifier:
    """Captures contact notifications instead of sending real email."""

    def __init__(self) -> None:
        self.notices: list[ContactRequestNotice] = []

    def notify(self, notice: ContactRequestNotice) -> None:
        self.notices.append(notice)


@pytest.fixture
def notifier() -> RecordingNotifier:
    return RecordingNotifier()


@pytest.fixture
def client(
    settings: Settings, session_factory: sessionmaker[Session], notifier: RecordingNotifier
) -> Iterator[TestClient]:
    with TestClient(create_app(settings, session_factory, notifier)) as test_client:
        yield test_client


def login(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    return login(client, ADMIN_EMAIL, ADMIN_PASSWORD)


@pytest.fixture
def editor_headers(client: TestClient) -> dict[str, str]:
    return login(client, EDITOR_EMAIL, EDITOR_PASSWORD)
