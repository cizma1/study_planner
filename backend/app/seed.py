"""Add demo data to the local development database: python -m app.seed"""

from datetime import date, timedelta

from sqlalchemy import make_url, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import StudySession, Subject, Tag, Task, User
from app.security import hash_password

# Public on purpose, and listed in the README. This is why seeding is local only.
DEMO_PASSWORD = "demo-password"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def is_local(database_url: str) -> bool:
    return make_url(database_url).host in LOCAL_HOSTS


def build_ana(today: date) -> User:
    user = User(email="ana@example.com", password_hash=hash_password(DEMO_PASSWORD))
    biology = Subject(name="Biology", professor="Dr. Novak", exam_date=today + timedelta(days=21))
    history = Subject(name="History")
    exam = Tag(name="exam", color="#EF4444")
    reading = Tag(name="reading", color="#10B981")
    user.subjects = [biology, history]
    user.tags = [exam, reading]
    user.tasks = [
        Task(
            subject=biology,
            title="Review cell division",
            due_date=today + timedelta(days=2),
            notes="Mitosis makes two identical cells. Meiosis makes four different cells with half the chromosomes.",
            status="in_progress",
            tags=[exam, reading],
            study_sessions=[
                StudySession(studied_on=today - timedelta(days=1), minutes=45),
                StudySession(studied_on=today, minutes=30),
            ],
        ),
        Task(
            subject=biology,
            title="Practice exam questions",
            due_date=today + timedelta(days=14),
            tags=[exam],
        ),
        Task(
            subject=history,
            title="Read about the Industrial Revolution",
            notes="It began in Britain in the 18th century. Steam power and textile factories were central.",
            status="completed",
            tags=[reading],
            study_sessions=[StudySession(studied_on=today - timedelta(days=3), minutes=60)],
        ),
    ]
    return user


def build_ben(today: date) -> User:
    user = User(email="ben@example.com", password_hash=hash_password(DEMO_PASSWORD))
    # Shares a subject and tag name with Ana, which is allowed for different users.
    biology = Subject(name="Biology")
    maths = Subject(name="Mathematics", professor="Prof. Horvat", exam_date=today + timedelta(days=10))
    exam = Tag(name="exam", color="#8B5CF6")
    homework = Tag(name="homework")
    user.subjects = [biology, maths]
    user.tags = [exam, homework]
    user.tasks = [
        Task(
            subject=maths,
            title="Solve derivative exercises",
            due_date=today + timedelta(days=1),
            notes="The derivative of x^n is n * x^(n-1).",
            tags=[exam, homework],
        ),
        Task(
            subject=maths,
            title="Summarize integration rules",
            due_date=today + timedelta(days=5),
            status="in_progress",
            tags=[exam],
            study_sessions=[StudySession(studied_on=today, minutes=25)],
        ),
        Task(subject=biology, title="Label a plant cell diagram", status="completed", tags=[homework]),
    ]
    return user


def seed(db: Session) -> list[str]:
    """Add the demo users that do not exist yet, and return their emails."""
    today = date.today()
    added = []
    for user in (build_ana(today), build_ben(today)):
        if db.scalar(select(User.id).where(User.email == user.email)) is None:
            db.add(user)
            added.append(user.email)
    db.commit()
    return added


def main() -> None:
    if not is_local(settings.database_url):
        raise SystemExit("Refusing to seed: DATABASE_URL must point to localhost, because the demo password is public.")
    with SessionLocal() as db:
        added = seed(db)
    print(f"Added: {', '.join(added)}" if added else "Demo users already exist. Nothing was changed.")


if __name__ == "__main__":
    main()
