from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Subject, Tag, Task, User


def get_owned[Record: (Subject, Tag, Task)](
    db: Session, model: type[Record], record_id: int, user: User, *, lock: bool = False
) -> Record:
    """Find one of the user's records, or raise the same 404 for missing and for someone else's.

    Lock a record before changing it, so that two requests at the same moment take turns.
    """
    query = select(model).where(model.id == record_id, model.user_id == user.id)
    record = db.scalar(query.with_for_update(of=model) if lock else query)
    if record is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"{model.__name__} not found")
    return record
