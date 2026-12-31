from datetime import UTC, datetime, timedelta

import pytest
from helpers import create
from sqlalchemy import delete, event

from app.models import StudySession, Task

MISSING_ID = 2**31 - 1


def days_from_now(days):
    return (datetime.now(UTC).date() + timedelta(days=days)).isoformat()


@pytest.fixture
def sessions_path(ana):
    subject = create(ana, "/subjects", name="Biology")
    task = create(ana, "/tasks", title="Read chapter 1", subject_id=subject["id"])
    return f"/tasks/{task['id']}/sessions"


def test_create_study_session(ana, db, sessions_path):
    response = ana.post(f"/api{sessions_path}", json={"studied_on": "2026-12-01", "minutes": 45})

    assert response.status_code == 201
    body = response.json()
    assert body.keys() == {"id", "task_id", "studied_on", "minutes", "created_at"}
    assert (body["studied_on"], body["minutes"]) == ("2026-12-01", 45)
    assert sessions_path == f"/tasks/{body['task_id']}/sessions"
    saved = db.get(StudySession, body["id"])
    assert (saved.task_id, saved.studied_on.isoformat(), saved.minutes) == (body["task_id"], "2026-12-01", 45)


@pytest.mark.parametrize("minutes", [1, 1440])
@pytest.mark.parametrize("days", [0, 1])
def test_limits_are_accepted(ana, sessions_path, minutes, days):
    create(ana, sessions_path, studied_on=days_from_now(days), minutes=minutes)


@pytest.mark.parametrize(
    "fields",
    [
        {"minutes": 0},
        {"minutes": -5},
        {"minutes": 1441},
        {"minutes": 1.5},
        {"minutes": None},
        {"studied_on": days_from_now(2)},
        {"studied_on": "yesterday"},
        {"studied_on": None},
        {"task_id": 1},
    ],
)
def test_invalid_values_are_refused(ana, sessions_path, fields):
    response = ana.post(f"/api{sessions_path}", json={"studied_on": "2026-12-01", "minutes": 45} | fields)

    assert response.status_code == 422
    assert ana.get(f"/api{sessions_path}").json() == []


@pytest.mark.parametrize("fields", [{"minutes": 45}, {"studied_on": "2026-12-01"}])
def test_both_fields_are_required(ana, sessions_path, fields):
    assert ana.post(f"/api{sessions_path}", json=fields).status_code == 422


def test_sessions_are_listed_newest_first(ana, sessions_path):
    assert ana.get(f"/api{sessions_path}").json() == []
    days = ["2026-12-01", "2026-12-03", "2026-12-02", "2026-12-03"]
    sessions = [create(ana, sessions_path, studied_on=day, minutes=30) for day in days]

    response = ana.get(f"/api{sessions_path}")

    assert response.status_code == 200
    assert response.json() == [sessions[3], sessions[1], sessions[2], sessions[0]]


def test_list_contains_only_that_tasks_sessions(ana, sessions_path):
    create(ana, sessions_path, studied_on="2026-12-01", minutes=30)
    subject_id = ana.get("/api/subjects").json()[0]["id"]
    other = create(ana, "/tasks", title="Read chapter 2", subject_id=subject_id)

    assert ana.get(f"/api/tasks/{other['id']}/sessions").json() == []


def test_delete_study_session(ana, sessions_path):
    kept, deleted = [create(ana, sessions_path, studied_on="2026-12-01", minutes=m) for m in (30, 60)]

    response = ana.delete(f"/api/sessions/{deleted['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert ana.get(f"/api{sessions_path}").json() == [kept]


def test_task_deleted_at_the_same_moment(ana, db, connection, sessions_path):
    # Runs after the endpoint has checked the task, just before it saves.
    @event.listens_for(db, "before_flush", once=True)
    def delete_first(*_):
        connection.execute(delete(Task))

    response = ana.post(f"/api{sessions_path}", json={"studied_on": "2026-12-01", "minutes": 45})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


@pytest.mark.parametrize(("record_id", "status"), [("abc", 422), ("0", 422), (2**31, 422), (MISSING_ID, 404)])
@pytest.mark.parametrize(
    ("method", "path", "message"),
    [
        ("GET", "/api/tasks/{}/sessions", "Task not found"),
        ("POST", "/api/tasks/{}/sessions", "Task not found"),
        ("DELETE", "/api/sessions/{}", "Study session not found"),
    ],
)
def test_invalid_and_missing_ids(ana, method, path, message, record_id, status):
    body = {"studied_on": "2026-12-01", "minutes": 45} if method == "POST" else None

    response = ana.request(method, path.format(record_id), json=body)

    assert response.status_code == status
    if status == 404:
        assert response.json() == {"detail": message}
