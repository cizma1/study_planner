from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, make_url
from sqlalchemy.orm import Session

from app.config import settings
from app.database import build_engine, get_db
from app.main import app


def pytest_configure() -> None:
    """Stop before any test runs if the tests could touch the development database."""
    if not settings.test_database_url:
        pytest.exit("Set TEST_DATABASE_URL before running the tests.", returncode=1)

    test_url = make_url(settings.test_database_url)
    dev_url = make_url(settings.database_url)
    if (test_url.host, test_url.port, test_url.database) == (dev_url.host, dev_url.port, dev_url.database):
        pytest.exit("TEST_DATABASE_URL must not be the same database as DATABASE_URL.", returncode=1)


def use_engine(engine: Engine) -> None:
    def override() -> Generator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override


@pytest.fixture
def client() -> Generator[TestClient]:
    engine = build_engine(settings.test_database_url)
    use_engine(engine)
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client_without_database() -> Generator[TestClient]:
    # Nothing listens on port 1, so connecting fails immediately.
    engine = build_engine("postgresql+psycopg://secret_user:secret_password@127.0.0.1:1/secret_db")
    use_engine(engine)
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
