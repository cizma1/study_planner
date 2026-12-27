import pytest
from sqlalchemy import func, select

from app import seed as seed_module
from app.config import settings
from app.models import Base, Task, User
from app.security import verify_password
from app.seed import DEMO_PASSWORD, is_local, seed


def row_counts(db):
    return {t.name: db.scalar(select(func.count()).select_from(t)) for t in Base.metadata.sorted_tables}


def test_seed_twice_adds_data_once(db):
    assert seed(db) == ["ana@example.com", "ben@example.com"]
    first = row_counts(db)
    assert all(first.values())

    assert seed(db) == []
    assert row_counts(db) == first


def test_seed_keeps_edits_and_adds_only_missing_users(db):
    seed(db)
    task = db.scalars(select(Task).join(User).where(User.email == "ana@example.com")).first()
    task.title = "My edit"
    db.delete(db.scalar(select(User).where(User.email == "ben@example.com")))
    db.commit()

    assert seed(db) == ["ben@example.com"]
    assert db.scalar(select(func.count()).where(Task.title == "My edit")) == 1


def test_seed_covers_the_cases_worth_checking_by_hand(db):
    seed(db)

    for user in db.scalars(select(User)):
        assert {task.status for task in user.tasks} == {"pending", "in_progress", "completed"}
        assert {subject.professor is None for subject in user.subjects} == {True, False}
        assert len({tag.color for tag in user.tags}) == len(user.tags) > 1
        for task in user.tasks:
            assert task.subject.user_id == user.id
            assert all(tag.user_id == user.id for tag in task.tags)


def test_seed_stores_hashed_passwords(db):
    seed(db)

    for user in db.scalars(select(User)):
        assert user.password_hash.startswith("$argon2")
        assert verify_password(DEMO_PASSWORD, user.password_hash)
        assert not verify_password("wrong-password", user.password_hash)


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("postgresql+psycopg://user@localhost:5432/db", True),
        ("postgresql+psycopg://user@127.0.0.1/db", True),
        ("postgresql+psycopg://user:pw@db.example.com/db", False),
        ("postgresql+psycopg://user:pw@localhost.example.com/db", False),
        ("postgresql+psycopg://user@/db?host=db.example.com", False),
    ],
)
def test_is_local(url, expected):
    assert is_local(url) is expected


def test_seed_refuses_a_remote_database(monkeypatch):
    monkeypatch.setattr(settings, "database_url", "postgresql+psycopg://user:pw@db.example.com/db")
    monkeypatch.setattr(seed_module, "SessionLocal", lambda: pytest.fail("Connected to a remote database"))

    with pytest.raises(SystemExit, match="Refusing to seed"):
        seed_module.main()
