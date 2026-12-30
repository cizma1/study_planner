from datetime import UTC, date, datetime

import pytest
from helpers import create
from sqlalchemy import delete, event, func, select, update

from app.models import StudySession, Subject, Tag, Task

MISSING_ID = 2**31 - 1


@pytest.fixture
def biology(ana):
    return create(ana, "/subjects", name="Biology", professor="Dr. Novak", exam_date="2027-02-15")


@pytest.fixture
def exam(ana):
    return create(ana, "/tags", name="exam", color="#EF4444")


@pytest.fixture
def reading(ana):
    return create(ana, "/tags", name="reading")


@pytest.fixture
def task(ana, biology, exam):
    """A task with every field filled in."""
    return create(
        ana,
        "/tasks",
        title="Review cell division",
        subject_id=biology["id"],
        due_date="2027-01-20",
        notes="Mitosis and meiosis",
        status="in_progress",
        tag_ids=[exam["id"]],
    )


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


# Creating


def test_create_task_returns_its_full_subject_and_tags(ana, db, biology, exam, reading):
    response = ana.post(
        "/api/tasks",
        json={
            "title": "  Review cell division ",
            "subject_id": biology["id"],
            "due_date": "2027-01-20",
            "notes": "Mitosis",
            "status": "completed",
            "tag_ids": [reading["id"], exam["id"]],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body.pop("created_at") == body.pop("updated_at")
    saved = db.get(Task, body.pop("id"))
    assert body == {
        "title": "Review cell division",
        "subject": biology,
        "due_date": "2027-01-20",
        "notes": "Mitosis",
        "status": "completed",
        "tags": [exam, reading],
    }
    assert (saved.title, saved.subject_id, saved.due_date) == (body["title"], biology["id"], date(2027, 1, 20))
    assert (saved.notes, saved.status, {tag.id for tag in saved.tags}) == (
        "Mitosis",
        "completed",
        {exam["id"], reading["id"]},
    )


def test_only_title_and_subject_are_required(ana, biology):
    body = create(ana, "/tasks", title="Read", subject_id=biology["id"])

    assert (body["due_date"], body["notes"], body["status"], body["tags"]) == (None, None, "pending", [])


@pytest.mark.parametrize("missing", ["title", "subject_id"])
def test_title_and_subject_are_required(ana, biology, missing):
    fields = {"title": "Read", "subject_id": biology["id"]}
    del fields[missing]

    assert ana.post("/api/tasks", json=fields).status_code == 422


def test_longest_values_are_accepted_and_notes_are_kept_as_typed(ana, biology):
    notes = "  two\n\n  lines \n".ljust(10_000)

    body = create(ana, "/tasks", title="t" * 200, subject_id=biology["id"], notes=notes)

    assert (len(body["title"]), body["notes"]) == (200, notes)


INVALID = [
    {"title": None},
    {"title": " \n"},
    {"title": "t" * 201},
    {"title": "Re\0ad"},
    {"subject_id": None},
    {"subject_id": "biology"},
    {"subject_id": 2**31},
    {"due_date": "tomorrow"},
    {"notes": "n" * 10_001},
    {"notes": "no\0tes"},
    {"status": None},
    {"status": "done"},
    {"tag_ids": None},
    {"tag_ids": [2**31]},
    {"tag_ids": ["exam"]},
    {"tags": []},
    {"user_id": 1},
]


@pytest.mark.parametrize("fields", INVALID)
def test_invalid_values_are_refused(ana, biology, task, fields):
    created = ana.post("/api/tasks", json={"title": "Other", "subject_id": biology["id"]} | fields)
    edited = ana.patch(f"/api/tasks/{task['id']}", json=fields)

    assert (created.status_code, edited.status_code) == (422, 422)
    assert ana.get("/api/tasks").json() == [task]


@pytest.mark.parametrize(
    ("fields", "message"),
    [({"subject_id": MISSING_ID}, "Subject not found"), ({"tag_ids": [MISSING_ID]}, "Tag not found")],
)
def test_missing_subject_or_tag_saves_nothing(ana, biology, exam, task, fields, message):
    if "tag_ids" in fields:
        fields = {"tag_ids": [exam["id"], MISSING_ID]}

    created = ana.post("/api/tasks", json={"title": "Other", "subject_id": biology["id"]} | fields)
    edited = ana.patch(f"/api/tasks/{task['id']}", json={"title": "Changed"} | fields)

    assert (created.status_code, edited.status_code) == (404, 404)
    assert created.json() == edited.json() == {"detail": message}
    assert ana.get("/api/tasks").json() == [task]


@pytest.mark.parametrize("model", [Subject, Tag])
@pytest.mark.parametrize("method", ["POST", "PATCH"])
def test_subject_or_tag_deleted_at_the_same_moment(ana, db, connection, biology, task, model, method):
    subject = create(ana, "/subjects", name="Short-lived")
    tag = create(ana, "/tags", name="short-lived")
    doomed = subject if model is Subject else tag

    # Runs after the endpoint has checked the subject and tags, just before it saves.
    @event.listens_for(db, "before_flush", once=True)
    def delete_first(*_):
        connection.execute(delete(model).where(model.id == doomed["id"]))

    path = "/api/tasks" if method == "POST" else f"/api/tasks/{task['id']}"
    response = ana.request(
        method, path, json={"title": "Too late", "subject_id": subject["id"], "tag_ids": [tag["id"]]}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": f"{model.__name__} not found"}
    assert ana.get("/api/tasks").json() == [task]


@pytest.mark.parametrize("method", ["POST", "PATCH"])
def test_task_deleted_right_after_saving(ana, db, connection, biology, task, method):
    @event.listens_for(db, "after_commit", once=True)
    def delete_task(*_):
        connection.execute(delete(Task))

    path = "/api/tasks" if method == "POST" else f"/api/tasks/{task['id']}"
    response = ana.request(method, path, json={"title": "Saved", "subject_id": biology["id"]})

    assert response.status_code == (201 if method == "POST" else 200)
    assert (response.json()["title"], response.json()["subject"]) == ("Saved", biology)


# Listing and getting


def test_tasks_are_listed_by_due_date_with_undated_last(ana, biology):
    assert ana.get("/api/tasks").json() == []
    dates = [None, "2027-03-01", "2027-01-01", None, "2027-01-01"]
    tasks = [create(ana, "/tasks", title="Read", subject_id=biology["id"], due_date=due) for due in dates]

    response = ana.get("/api/tasks")

    assert response.status_code == 200
    assert response.json() == [tasks[2], tasks[4], tasks[1], tasks[0], tasks[3]]


def test_filter_by_status(ana, biology):
    tasks = {
        status: create(ana, "/tasks", title="Read", subject_id=biology["id"], status=status)
        for status in ("pending", "in_progress", "completed")
    }

    for status, task in tasks.items():
        response = ana.get("/api/tasks", params={"status": status})
        assert response.status_code == 200
        assert response.json() == [task]


@pytest.mark.parametrize("status", ["done", "", "PENDING"])
def test_unknown_status_filter_is_refused(ana, status):
    assert ana.get("/api/tasks", params={"status": status}).status_code == 422


def test_listing_many_tasks_needs_no_more_queries(ana, db, connection):
    def add_tasks(number):
        for i in range(number):
            subject = create(ana, "/subjects", name=f"Subject {number}-{i}")
            tag = create(ana, "/tags", name=f"tag {number}-{i}")
            create(ana, "/tasks", title="Read", subject_id=subject["id"], tag_ids=[tag["id"]])

    def count_queries():
        db.expunge_all()
        queries = []
        listener = lambda *args: queries.append(args[2])
        event.listen(connection, "before_cursor_execute", listener)
        tasks = ana.get("/api/tasks").json()
        event.remove(connection, "before_cursor_execute", listener)
        return len(tasks), len([query for query in queries if query.startswith("SELECT")])

    add_tasks(2)
    few, queries_for_few = count_queries()
    add_tasks(10)
    many, queries_for_many = count_queries()

    assert (few, many) == (2, 12)
    assert queries_for_few == queries_for_many


def test_get_task(ana, task):
    response = ana.get(f"/api/tasks/{task['id']}")

    assert response.status_code == 200
    assert response.json() == task


# Editing


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "Review mitosis"},
        {"due_date": "2027-02-01"},
        {"due_date": None},
        {"notes": "Meiosis"},
        {"notes": None},
        {"status": "completed"},
        {},
    ],
)
def test_edit_changes_only_the_fields_sent(ana, task, changes):
    response = ana.patch(f"/api/tasks/{task['id']}", json=changes)

    assert response.status_code == 200
    # Everything in a test shares one transaction, so updated_at stays the same here.
    assert response.json() == task | changes
    assert ana.get(f"/api/tasks/{task['id']}").json() == task | changes


def test_move_task_to_another_subject(ana, task):
    history = create(ana, "/subjects", name="History")

    response = ana.patch(f"/api/tasks/{task['id']}", json={"subject_id": history["id"]})

    assert response.json() == task | {"subject": history}


def test_tags_are_replaced_and_removed(ana, task, exam, reading):
    def set_tags(*tags):
        response = ana.patch(f"/api/tasks/{task['id']}", json={"tag_ids": [tag["id"] for tag in tags]})
        assert response.status_code == 200
        assert ana.get(f"/api/tasks/{task['id']}").json() == response.json()
        return response.json()["tags"]

    assert set_tags(reading, exam) == [exam, reading]
    assert set_tags(reading, reading) == [reading]
    assert set_tags() == []


@pytest.mark.parametrize("changes", [{"title": "Changed"}, {"tag_ids": []}, {}])
def test_updated_at_changes_on_every_edit(ana, db, task, changes):
    long_ago = datetime(2026, 1, 1, tzinfo=UTC)
    db.execute(update(Task).values(updated_at=long_ago))
    db.commit()

    body = ana.patch(f"/api/tasks/{task['id']}", json=changes).json()

    assert (datetime.fromisoformat(body["updated_at"]) > long_ago) == bool(changes)


# Deleting


def test_delete_task_keeps_its_subject_and_tags(ana, db, task):
    db.add(StudySession(task_id=task["id"], studied_on=date(2026, 12, 1), minutes=30))
    db.commit()

    response = ana.delete(f"/api/tasks/{task['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert [count(db, model) for model in (Task, StudySession, Subject, Tag)] == [0, 0, 1, 1]


@pytest.mark.parametrize(
    ("task_id", "status"), [("abc", 422), ("0", 422), (str(2**31), 422), (str(MISSING_ID), 404)]
)
@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_invalid_and_missing_ids(ana, method, task_id, status):
    response = ana.request(method, f"/api/tasks/{task_id}", json={} if method == "PATCH" else None)

    assert response.status_code == status
    if status == 404:
        assert response.json() == {"detail": "Task not found"}
