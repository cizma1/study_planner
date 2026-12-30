from datetime import date, datetime

from sqlalchemy import CheckConstraint, Column, ForeignKey, MetaData, Table, Text, UniqueConstraint, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import DateTime

TASK_STATUSES = ("pending", "in_progress", "completed")
DEFAULT_TAG_COLOR = "#3B82F6"


class Base(DeclarativeBase):
    # Fixed constraint names, so later migrations can refer to them.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {str: Text, datetime: DateTime(timezone=True)}


# The database handles deletes (ON DELETE), so relationships use passive_deletes.

task_tags = Table(
    "task_tags",
    Base.metadata,
    Column("task_id", ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True, index=True),
)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("email = lower(email)", name="email_lowercase"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    token_version: Mapped[int] = mapped_column(server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    subjects: Mapped[list[Subject]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    tasks: Mapped[list[Task]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    tags: Mapped[list[Tag]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (
        # Also serves as the index on user_id.
        UniqueConstraint("user_id", "name"),
        CheckConstraint(r"name ~ '\S'", name="name_not_blank"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str]
    professor: Mapped[str | None]
    exam_date: Mapped[date | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    user: Mapped[User] = relationship(back_populates="subjects")
    # "all" leaves tasks alone, so the database refuses to delete a subject that has any.
    tasks: Mapped[list[Task]] = relationship(back_populates="subject", passive_deletes="all")


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(r"title ~ '\S'", name="title_not_blank"),
        CheckConstraint(f"status IN {TASK_STATUSES}", name="status_valid"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    # NO ACTION refuses to delete a subject with tasks, but unlike RESTRICT it
    # still allows deleting a user together with their subjects and tasks.
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id", ondelete="NO ACTION"), index=True)
    title: Mapped[str]
    due_date: Mapped[date | None]
    notes: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default="pending")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    user: Mapped[User] = relationship(back_populates="tasks")
    # Loaded in the same query as the task, which can then never appear without its subject.
    subject: Mapped[Subject] = relationship(back_populates="tasks", lazy="joined", innerjoin=True)
    tags: Mapped[list[Tag]] = relationship(
        secondary=task_tags, back_populates="tasks", order_by="Tag.name", passive_deletes=True
    )
    study_sessions: Mapped[list[StudySession]] = relationship(
        back_populates="task", cascade="all, delete-orphan", passive_deletes=True
    )


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (
        # Also serves as the index on user_id.
        UniqueConstraint("user_id", "name"),
        CheckConstraint(r"name ~ '\S'", name="name_not_blank"),
        CheckConstraint("color ~ '^#[0-9A-Fa-f]{6}$'", name="color_hex"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str]
    color: Mapped[str] = mapped_column(server_default=DEFAULT_TAG_COLOR)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    user: Mapped[User] = relationship(back_populates="tags")
    tasks: Mapped[list[Task]] = relationship(secondary=task_tags, back_populates="tags", passive_deletes=True)


class StudySession(Base):
    __tablename__ = "study_sessions"
    __table_args__ = (CheckConstraint("minutes > 0", name="minutes_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    studied_on: Mapped[date]
    minutes: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    task: Mapped[Task] = relationship(back_populates="study_sessions")
