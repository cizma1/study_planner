from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings


def build_engine(url: str) -> Engine:
    # pool_pre_ping replaces dead connections, so the app recovers when
    # PostgreSQL restarts.
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


engine = build_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)


def get_db() -> Generator[Session]:
    with SessionLocal() as session:
        yield session
