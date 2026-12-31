from collections.abc import Generator
from contextlib import contextmanager

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import Engine, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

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


# Constraint name: the status code and message to answer with when it is broken.
Refusals = dict[str, tuple[int, str]]


@contextmanager
def refusing(db: Session, refusals: Refusals) -> Generator[None]:
    """Turn broken constraints into responses.

    The database decides, so two requests at the same moment cannot both succeed.
    """
    try:
        yield
    except IntegrityError as error:
        db.rollback()
        refusal = refusals.get(error.orig.diag.constraint_name)
        if refusal is None:
            raise
        raise HTTPException(*refusal) from None


def commit_or_refuse(db: Session, refusals: Refusals) -> None:
    with refusing(db, refusals):
        db.commit()


def save[Response: BaseModel](
    db: Session, record: DeclarativeBase, response_model: type[Response], refusals: Refusals
) -> Response:
    """Save a new or changed record and return the response for it."""
    with refusing(db, refusals):
        db.add(record)
        db.flush()
        db.refresh(record)
        # Built before committing: right after it, another request could delete the record.
        response = response_model.model_validate(record)
        db.commit()
    return response
