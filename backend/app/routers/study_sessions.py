from collections.abc import Sequence

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.database import commit_or_refuse
from app.dependencies import CurrentUser, DbSession
from app.models import StudySession, Task
from app.ownership import get_owned
from app.schemas import RecordId, StudySessionCreate, StudySessionResponse

router = APIRouter(tags=["study sessions"])

# Broken only if the task is deleted between checking it and saving the session.
JUST_DELETED = {"fk_study_sessions_task_id": (status.HTTP_404_NOT_FOUND, "Task not found")}


@router.get("/tasks/{task_id}/sessions", response_model=list[StudySessionResponse])
def list_study_sessions(task_id: RecordId, user: CurrentUser, db: DbSession) -> Sequence[StudySession]:
    task = get_owned(db, Task, task_id, user)
    return db.scalars(
        select(StudySession)
        .where(StudySession.task_id == task.id)
        .order_by(StudySession.studied_on.desc(), StudySession.id.desc())
    ).all()


@router.post(
    "/tasks/{task_id}/sessions", status_code=status.HTTP_201_CREATED, response_model=StudySessionResponse
)
def create_study_session(
    task_id: RecordId, data: StudySessionCreate, user: CurrentUser, db: DbSession
) -> StudySession:
    task = get_owned(db, Task, task_id, user)
    study_session = StudySession(task_id=task.id, **data.model_dump())
    db.add(study_session)
    commit_or_refuse(db, JUST_DELETED)
    return study_session


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_study_session(session_id: RecordId, user: CurrentUser, db: DbSession) -> None:
    # A study session has no user of its own; it belongs to whoever owns its task.
    study_session = db.scalar(
        select(StudySession).join(StudySession.task).where(StudySession.id == session_id, Task.user_id == user.id)
    )
    if study_session is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Study session not found")
    db.delete(study_session)
    db.commit()
