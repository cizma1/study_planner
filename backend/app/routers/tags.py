from collections.abc import Sequence

from fastapi import APIRouter, status
from sqlalchemy import select

from app.database import commit_or_refuse
from app.dependencies import CurrentUser, DbSession
from app.models import Tag
from app.ownership import get_owned
from app.schemas import RecordId, TagCreate, TagResponse, TagUpdate

router = APIRouter(prefix="/tags", tags=["tags"])

DUPLICATE_NAME = {"uq_tags_user_id_name": (status.HTTP_409_CONFLICT, "You already have a tag with this name")}


@router.get("", response_model=list[TagResponse])
def list_tags(user: CurrentUser, db: DbSession) -> Sequence[Tag]:
    return db.scalars(select(Tag).where(Tag.user_id == user.id).order_by(Tag.name, Tag.id)).all()


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TagResponse)
def create_tag(data: TagCreate, user: CurrentUser, db: DbSession) -> Tag:
    tag = Tag(user_id=user.id, **data.model_dump())
    db.add(tag)
    commit_or_refuse(db, DUPLICATE_NAME)
    return tag


@router.get("/{tag_id}", response_model=TagResponse)
def get_tag(tag_id: RecordId, user: CurrentUser, db: DbSession) -> Tag:
    return get_owned(db, Tag, tag_id, user)


@router.patch("/{tag_id}", response_model=TagResponse)
def update_tag(tag_id: RecordId, data: TagUpdate, user: CurrentUser, db: DbSession) -> Tag:
    tag = get_owned(db, Tag, tag_id, user, lock=True)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(tag, field, value)
    commit_or_refuse(db, DUPLICATE_NAME)
    return tag


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: RecordId, user: CurrentUser, db: DbSession) -> None:
    db.delete(get_owned(db, Tag, tag_id, user, lock=True))
    db.commit()
