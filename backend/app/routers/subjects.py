from collections.abc import Sequence

from fastapi import APIRouter, status
from sqlalchemy import select

from app.database import commit_or_refuse
from app.dependencies import CurrentUser, DbSession
from app.models import Subject
from app.ownership import get_owned
from app.schemas import RecordId, SubjectCreate, SubjectResponse, SubjectUpdate

router = APIRouter(prefix="/subjects", tags=["subjects"])

DUPLICATE_NAME = {"uq_subjects_user_id_name": (status.HTTP_409_CONFLICT, "You already have a subject with this name")}
HAS_TASKS = {"fk_tasks_subject_id": (status.HTTP_409_CONFLICT, "This subject still has tasks")}


@router.get("", response_model=list[SubjectResponse])
def list_subjects(user: CurrentUser, db: DbSession) -> Sequence[Subject]:
    return db.scalars(select(Subject).where(Subject.user_id == user.id).order_by(Subject.name, Subject.id)).all()


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SubjectResponse)
def create_subject(data: SubjectCreate, user: CurrentUser, db: DbSession) -> Subject:
    subject = Subject(user_id=user.id, **data.model_dump())
    db.add(subject)
    commit_or_refuse(db, DUPLICATE_NAME)
    return subject


@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(subject_id: RecordId, user: CurrentUser, db: DbSession) -> Subject:
    return get_owned(db, Subject, subject_id, user)


@router.patch("/{subject_id}", response_model=SubjectResponse)
def update_subject(subject_id: RecordId, data: SubjectUpdate, user: CurrentUser, db: DbSession) -> Subject:
    subject = get_owned(db, Subject, subject_id, user, lock=True)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(subject, field, value)
    commit_or_refuse(db, DUPLICATE_NAME)
    return subject


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: RecordId, user: CurrentUser, db: DbSession) -> None:
    db.delete(get_owned(db, Subject, subject_id, user, lock=True))
    commit_or_refuse(db, HAS_TASKS)
