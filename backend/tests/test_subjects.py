import pytest
from helpers import create
from sqlalchemy import func, select

from app.models import Subject, Task

FULL = {"name": "Biology", "professor": "Dr. Novak", "exam_date": "2027-02-15"}


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_create_subject(ana, db):
    response = ana.post("/api/subjects", json=FULL)

    assert response.status_code == 201
    body = response.json()
    assert body.keys() == {"id", "name", "professor", "exam_date", "created_at"}
    assert FULL.items() <= body.items()
    saved = db.get(Subject, body["id"])
    assert (saved.name, saved.professor, saved.exam_date.isoformat()) == tuple(FULL.values())


def test_only_the_name_is_required(ana):
    body = create(ana, "/subjects", name="History")

    assert (body["professor"], body["exam_date"]) == (None, None)


def test_subjects_are_listed_by_name(ana):
    assert ana.get("/api/subjects").json() == []
    subjects = [create(ana, "/subjects", name=name) for name in ("Physics", "Art", "History")]

    response = ana.get("/api/subjects")

    assert response.status_code == 200
    assert response.json() == sorted(subjects, key=lambda subject: subject["name"])


def test_get_subject(ana):
    subject = create(ana, "/subjects", **FULL)

    response = ana.get(f"/api/subjects/{subject['id']}")

    assert response.status_code == 200
    assert response.json() == subject


@pytest.mark.parametrize(
    "changes", [{"name": "Botany"}, {"professor": "Dr. Kos"}, {"exam_date": "2027-03-01"}, {"name": "Biology"}, {}]
)
def test_edit_changes_only_the_fields_sent(ana, changes):
    subject = create(ana, "/subjects", **FULL)

    response = ana.patch(f"/api/subjects/{subject['id']}", json=changes)

    assert response.status_code == 200
    assert response.json() == subject | changes
    assert ana.get(f"/api/subjects/{subject['id']}").json() == subject | changes


@pytest.mark.parametrize("field", ["professor", "exam_date"])
def test_null_clears_an_optional_field(ana, field):
    subject = create(ana, "/subjects", **FULL)

    response = ana.patch(f"/api/subjects/{subject['id']}", json={field: None})

    assert response.json() == subject | {field: None}


def test_text_is_trimmed(ana):
    body = create(ana, "/subjects", name="  Biology\n", professor="\tDr. Novak ")

    assert (body["name"], body["professor"]) == ("Biology", "Dr. Novak")


def test_blank_professor_is_saved_as_null(ana):
    subject = create(ana, "/subjects", name="Biology", professor="  ")
    assert subject["professor"] is None

    ana.patch(f"/api/subjects/{subject['id']}", json={"professor": "Dr. Novak"})
    assert ana.patch(f"/api/subjects/{subject['id']}", json={"professor": ""}).json()["professor"] is None


def test_longest_values_are_accepted(ana):
    body = create(ana, "/subjects", name=f" {'n' * 100} ", professor="p" * 100)

    assert (len(body["name"]), len(body["professor"])) == (100, 100)


INVALID = [
    {"name": None},
    {"name": ""},
    {"name": " \n\t"},
    {"name": "n" * 101},
    {"name": "Bio\0logy"},
    {"name": 5},
    {"professor": "p" * 101},
    {"professor": "Dr.\0Novak"},
    {"exam_date": "15.02.2027"},
    {"exam_date": "2027-02-30"},
    {"exam_date": "2027-02-15T10:00:00"},
    {"profesor": "Dr. Novak"},
    {"user_id": 1},
]


@pytest.mark.parametrize("fields", INVALID)
def test_invalid_values_are_refused(ana, db, fields):
    subject = create(ana, "/subjects", **FULL)

    created = ana.post("/api/subjects", json={"name": "Other"} | fields)
    edited = ana.patch(f"/api/subjects/{subject['id']}", json=fields)

    assert (created.status_code, edited.status_code) == (422, 422)
    assert ana.get("/api/subjects").json() == [subject]


def test_name_is_required(ana):
    assert ana.post("/api/subjects", json={}).status_code == 422


def test_duplicate_name_is_refused(ana):
    biology = create(ana, "/subjects", **FULL)
    history = create(ana, "/subjects", name="History")

    created = ana.post("/api/subjects", json={"name": " Biology "})
    renamed = ana.patch(f"/api/subjects/{history['id']}", json={"name": "Biology", "professor": "Dr. Kos"})

    assert (created.status_code, renamed.status_code) == (409, 409)
    assert created.json() == renamed.json() == {"detail": "You already have a subject with this name"}
    assert ana.get("/api/subjects").json() == [biology, history]


def test_two_users_can_use_the_same_name(ana, ben):
    create(ana, "/subjects", name="Biology")
    create(ben, "/subjects", name="Biology")


def test_names_are_case_sensitive(ana):
    create(ana, "/subjects", name="Biology")
    create(ana, "/subjects", name="biology")


def test_delete_subject(ana, db):
    subject = create(ana, "/subjects", **FULL)

    response = ana.delete(f"/api/subjects/{subject['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert count(db, Subject) == 0


def test_subject_with_tasks_is_not_deleted(ana, db):
    subject = db.get(Subject, create(ana, "/subjects", **FULL)["id"])
    db.add(Task(user_id=subject.user_id, subject_id=subject.id, title="Read chapter 1"))
    db.commit()

    response = ana.delete(f"/api/subjects/{subject.id}")

    assert response.status_code == 409
    assert response.json() == {"detail": "This subject still has tasks"}
    assert (count(db, Subject), count(db, Task)) == (1, 1)


@pytest.mark.parametrize("subject_id", ["abc", "1.5", "0", "-1", str(2**31), "9" * 30])
@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_invalid_id_is_refused(ana, method, subject_id):
    response = ana.request(method, f"/api/subjects/{subject_id}", json={} if method == "PATCH" else None)

    assert response.status_code == 422


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_missing_subject_is_not_found(ana, method):
    response = ana.request(method, f"/api/subjects/{2**31 - 1}", json={} if method == "PATCH" else None)

    assert response.status_code == 404
    assert response.json() == {"detail": "Subject not found"}
