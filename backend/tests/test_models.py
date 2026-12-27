from datetime import UTC, date, datetime

import pytest
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError

from app.models import StudySession, Subject, Tag, Task, User, task_tags


@pytest.fixture
def user(db):
    return add(db, User(email="ana@example.com", password_hash="hash"))


@pytest.fixture
def other_user(db):
    return add(db, User(email="ben@example.com", password_hash="hash"))


@pytest.fixture
def subject(db, user):
    return add(db, Subject(user=user, name="Biology"))


@pytest.fixture
def task(db, user, subject):
    return add(db, Task(user=user, subject=subject, title="Read chapter 1"))


def add(db, record):
    db.add(record)
    db.commit()
    return record


def assert_rejected(db, record, constraint):
    """The database refuses the record because of this exact constraint or column."""
    db.add(record)
    with pytest.raises(IntegrityError) as error:
        db.commit()
    db.rollback()
    diagnostics = error.value.orig.diag
    assert constraint in (diagnostics.constraint_name, diagnostics.column_name)


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


# Defaults


def test_defaults(db, user, subject, task):
    tag = add(db, Tag(user=user, name="exam"))

    assert user.token_version == 0
    assert task.status == "pending"
    assert tag.color == "#3B82F6"
    for record in (user, subject, task, tag):
        assert record.created_at is not None


def test_updated_at_changes_on_edit(db, user, subject):
    old = datetime(2020, 1, 1, tzinfo=UTC)
    task = add(db, Task(user=user, subject=subject, title="Read", updated_at=old))

    task.title = "Read again"
    db.commit()

    assert task.updated_at > old


# Users


def test_duplicate_email_is_rejected(db, user):
    assert_rejected(db, User(email=user.email, password_hash="hash"), "uq_users_email")


def test_uppercase_email_is_rejected(db):
    assert_rejected(db, User(email="Ana@example.com", password_hash="hash"), "ck_users_email_lowercase")


# Subjects


def test_subject_professor_and_exam_date_are_optional(db, user):
    without = add(db, Subject(user=user, name="Chemistry"))
    complete = add(db, Subject(user=user, name="Physics", professor="Dr. Novak", exam_date=date(2027, 2, 1)))

    assert (without.professor, without.exam_date) == (None, None)
    assert (complete.professor, complete.exam_date) == ("Dr. Novak", date(2027, 2, 1))


def test_duplicate_subject_name_is_rejected_per_user(db, user, other_user, subject):
    add(db, Subject(user=other_user, name=subject.name))

    assert_rejected(db, Subject(user_id=user.id, name=subject.name), "uq_subjects_user_id_name")


@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
def test_blank_subject_name_is_rejected(db, user, name):
    assert_rejected(db, Subject(user_id=user.id, name=name), "ck_subjects_name_not_blank")


# Tasks


def test_task_due_date_and_notes_are_optional(task):
    assert (task.due_date, task.notes) == (None, None)


@pytest.mark.parametrize("status", ["pending", "in_progress", "completed"])
def test_valid_status_is_accepted(db, task, status):
    task.status = status
    db.commit()

    assert task.status == status


def test_unknown_status_is_rejected(db, user, subject):
    task = Task(user_id=user.id, subject_id=subject.id, title="Read", status="done")
    assert_rejected(db, task, "ck_tasks_status_valid")


@pytest.mark.parametrize("title", ["", "   "])
def test_blank_title_is_rejected(db, user, subject, title):
    assert_rejected(db, Task(user_id=user.id, subject_id=subject.id, title=title), "ck_tasks_title_not_blank")


def test_task_without_subject_is_rejected(db, user):
    assert_rejected(db, Task(user_id=user.id, title="Read"), "subject_id")


# Tags


@pytest.mark.parametrize("color", ["#EF4444", "#ef4444", "#000000"])
def test_valid_tag_color_is_accepted(db, user, color):
    assert add(db, Tag(user=user, name="exam", color=color)).color == color


@pytest.mark.parametrize("color", ["3B82F6", "#FFF", "#GGGGGG", "#3B82F6FF", "blue", "", "#3B82F6\n"])
def test_invalid_tag_color_is_rejected(db, user, color):
    assert_rejected(db, Tag(user_id=user.id, name="exam", color=color), "ck_tags_color_hex")


def test_null_tag_color_is_rejected(db, user):
    # Bypasses the model, which would leave a None color out and use the default.
    with pytest.raises(IntegrityError) as error:
        db.execute(insert(Tag).values(user_id=user.id, name="exam", color=None))

    assert error.value.orig.diag.column_name == "color"


def test_duplicate_tag_name_is_rejected_per_user(db, user, other_user):
    add(db, Tag(user=user, name="exam"))
    add(db, Tag(user=other_user, name="exam"))

    assert_rejected(db, Tag(user_id=user.id, name="exam"), "uq_tags_user_id_name")


def test_blank_tag_name_is_rejected(db, user):
    assert_rejected(db, Tag(user_id=user.id, name=" "), "ck_tags_name_not_blank")


# Study sessions


@pytest.mark.parametrize("minutes", [0, -5])
def test_session_minutes_must_be_positive(db, task, minutes):
    session = StudySession(task_id=task.id, studied_on=date(2027, 1, 1), minutes=minutes)
    assert_rejected(db, session, "ck_study_sessions_minutes_positive")


# Relationships


def test_one_to_many(db, user, subject, task):
    add(db, Task(user=user, subject=subject, title="Read chapter 2"))
    for minutes in (25, 50):
        add(db, StudySession(task=task, studied_on=date(2027, 1, 1), minutes=minutes))
    db.expire_all()

    assert {t.title for t in subject.tasks} == {"Read chapter 1", "Read chapter 2"}
    assert {s.minutes for s in task.study_sessions} == {25, 50}


def test_many_to_many(db, user, subject, task):
    second_task = add(db, Task(user=user, subject=subject, title="Read chapter 2"))
    exam = add(db, Tag(user=user, name="exam", tasks=[task, second_task]))
    add(db, Tag(user=user, name="reading", tasks=[task]))
    db.expire_all()

    assert {t.name for t in task.tags} == {"exam", "reading"}
    assert {t.title for t in exam.tasks} == {"Read chapter 1", "Read chapter 2"}


def test_same_tag_twice_on_a_task_is_rejected(db, user, task):
    tag = add(db, Tag(user=user, name="exam", tasks=[task]))

    with pytest.raises(IntegrityError) as error:
        db.execute(insert(task_tags).values(task_id=task.id, tag_id=tag.id))

    assert error.value.orig.diag.constraint_name == "pk_task_tags"


# Deleting


def add_full_data(db, user):
    subject = Subject(user=user, name="History")
    task = Task(user=user, subject=subject, title="Essay")
    tag = Tag(user=user, name="writing", tasks=[task])
    session = StudySession(task=task, studied_on=date(2027, 1, 1), minutes=30)
    db.add_all([subject, task, tag, session])
    db.commit()
    db.expire_all()
    return subject, task, tag


def test_deleting_a_user_deletes_only_their_data(db, user, other_user):
    add_full_data(db, user)
    add_full_data(db, other_user)

    db.delete(user)
    db.commit()

    for model in (User, Subject, Task, Tag, StudySession, task_tags):
        assert count(db, model) == 1
    assert db.scalar(select(Task.user_id)) == other_user.id


def test_deleting_a_task_keeps_its_tags(db, user):
    _, task, _ = add_full_data(db, user)

    db.delete(task)
    db.commit()

    assert count(db, StudySession) == 0
    assert count(db, task_tags) == 0
    assert count(db, Tag) == 1


def test_deleting_a_tag_keeps_its_tasks(db, user):
    _, _, tag = add_full_data(db, user)

    db.delete(tag)
    db.commit()

    assert count(db, task_tags) == 0
    assert count(db, Task) == 1


def test_deleting_a_subject_with_tasks_is_refused(db, user):
    subject, _, _ = add_full_data(db, user)

    db.delete(subject)
    with pytest.raises(IntegrityError) as error:
        db.commit()
    db.rollback()

    assert error.value.orig.diag.constraint_name == "fk_tasks_subject_id"
    assert count(db, Subject) == 1


def test_deleting_a_subject_without_tasks(db, subject):
    db.delete(subject)
    db.commit()

    assert count(db, Subject) == 0
