from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.database import commit_or_refuse
from app.dependencies import CurrentUser, DbSession
from app.models import Subject, Tag, Task, User
from app.ownership import get_owned
from app.schemas import RecordId, TaskCreate, TaskResponse, TaskStatus, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])

# Broken only if the subject or tag is deleted between checking it and saving the task.
JUST_DELETED = {
    "fk_tasks_subject_id": (status.HTTP_404_NOT_FOUND, "Subject not found"),
    "fk_task_tags_tag_id": (status.HTTP_404_NOT_FOUND, "Tag not found"),
}


def get_owned_tags(db: Session, tag_ids: list[int], user: User) -> list[Tag]:
    owned = {tag.id: tag for tag in db.scalars(select(Tag).where(Tag.user_id == user.id))}
    wanted = set(tag_ids)
    if not wanted <= owned.keys():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tag not found")
    return [owned[tag_id] for tag_id in wanted]


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    user: CurrentUser, db: DbSession, task_status: Annotated[TaskStatus | None, Query(alias="status")] = None
) -> Sequence[Task]:
    query = (
        select(Task)
        .where(Task.user_id == user.id)
        .order_by(Task.due_date.nulls_last(), Task.id)
        # One query for all subjects and one for all tags, instead of two per task.
        .options(selectinload(Task.subject), selectinload(Task.tags))
    )
    if task_status is not None:
        query = query.where(Task.status == task_status)
    return db.scalars(query).all()


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
def create_task(data: TaskCreate, user: CurrentUser, db: DbSession) -> Task:
    get_owned(db, Subject, data.subject_id, user)
    tags = get_owned_tags(db, data.tag_ids, user)
    task = Task(user_id=user.id, tags=tags, **data.model_dump(exclude={"tag_ids"}))
    db.add(task)
    commit_or_refuse(db, JUST_DELETED)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: RecordId, user: CurrentUser, db: DbSession) -> Task:
    return get_owned(db, Task, task_id, user)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id: RecordId, data: TaskUpdate, user: CurrentUser, db: DbSession) -> Task:
    task = get_owned(db, Task, task_id, user, lock=True)
    changes = data.model_dump(exclude_unset=True)
    if "subject_id" in changes:
        get_owned(db, Subject, changes["subject_id"], user)
    if "tag_ids" in changes:
        changes["tags"] = get_owned_tags(db, changes.pop("tag_ids"), user)
    # Replacing tags reads the old ones, which would otherwise save the other changes too early.
    with db.no_autoflush:
        for field, value in changes.items():
            setattr(task, field, value)
    if changes:
        # Set here because the model's onupdate misses an edit that changes only tags.
        task.updated_at = func.now()
    commit_or_refuse(db, JUST_DELETED)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: RecordId, user: CurrentUser, db: DbSession) -> None:
    db.delete(get_owned(db, Task, task_id, user, lock=True))
    db.commit()
