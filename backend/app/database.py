from collections.abc import Generator

from fastapi import HTTPException
from sqlalchemy import Engine, create_engine
from sqlalchemy.exc import IntegrityError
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


def commit_or_refuse(db: Session, refusals: dict[str, tuple[int, str]]) -> None:
    """Commit, and answer with a status code and message if one of these constraints is broken.

    The database decides, so two requests at the same moment cannot both succeed.
    """
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        refusal = refusals.get(error.orig.diag.constraint_name)
        if refusal is None:
            raise
        raise HTTPException(*refusal) from None
