from collections.abc import Callable, Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, make_url, text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import build_engine, get_db
from app.main import app
from app.models import User
from app.security import create_token, hash_password

ALEMBIC_INI = Path(__file__).resolve().parent.parent / "alembic.ini"
TEST_PASSWORD = "Str0ng!pass"


def pytest_configure() -> None:
    """Stop before any test runs if the tests could touch the development database."""
    if not settings.test_database_url:
        pytest.exit("Set TEST_DATABASE_URL before running the tests.", returncode=1)

    # Compare names only: localhost and 127.0.0.1 are the same server.
    test_name = make_url(settings.test_database_url).database
    dev_name = make_url(settings.database_url).database
    if not test_name or test_name == dev_name:
        pytest.exit("TEST_DATABASE_URL must use a different database name than DATABASE_URL.", returncode=1)


def build_alembic_config(connection: Connection) -> Config:
    """Make Alembic use this connection instead of the development database."""
    config = Config(ALEMBIC_INI)
    config.attributes["connection"] = connection
    return config


@pytest.fixture(scope="session")
def test_engine() -> Generator[Engine]:
    """Rebuild the test database through the migrations, once per run."""
    engine = build_engine(settings.test_database_url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        command.upgrade(build_alembic_config(connection), "head")
    yield engine
    engine.dispose()


@pytest.fixture
def connection(test_engine: Engine) -> Generator[Connection]:
    """A connection whose changes are undone after the test."""
    with test_engine.connect() as connection:
        transaction = connection.begin()
        yield connection
        transaction.rollback()


@pytest.fixture
def alembic_config(connection: Connection) -> Config:
    return build_alembic_config(connection)


@pytest.fixture
def db(connection: Connection) -> Generator[Session]:
    """A session whose changes are undone after the test, even if it commits."""
    with Session(connection, join_transaction_mode="create_savepoint") as session:
        yield session


@pytest.fixture
def client(db: Session) -> Generator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client_without_database() -> Generator[TestClient]:
    # Nothing listens on port 1, so connecting fails immediately.
    engine = build_engine("postgresql+psycopg://secret_user:secret_password@127.0.0.1:1/secret_db")

    def override() -> Generator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def add_user(db: Session) -> Callable[[str], tuple[User, dict[str, str]]]:
    """Create a user and return them with the headers that log them in."""

    def add(email: str) -> tuple[User, dict[str, str]]:
        user = User(email=email, password_hash=hash_password(TEST_PASSWORD))
        db.add(user)
        db.commit()
        return user, bearer(create_token(user.id, user.token_version))

    return add


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ana(client: TestClient, add_user) -> TestClient:
    """A client logged in as a new user."""
    _, headers = add_user("ana.test@example.com")
    return TestClient(app, headers=headers)


@pytest.fixture
def ben(client: TestClient, add_user) -> TestClient:
    """A client logged in as a second user."""
    _, headers = add_user("ben.test@example.com")
    return TestClient(app, headers=headers)
