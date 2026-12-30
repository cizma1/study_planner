import pytest
from helpers import create
from sqlalchemy import func, select

from app.models import Subject, Tag, Task

FULL = {"name": "exam", "color": "#EF4444"}


def test_create_tag(ana, db):
    response = ana.post("/api/tags", json=FULL)

    assert response.status_code == 201
    body = response.json()
    assert body.keys() == {"id", "name", "color", "created_at"}
    assert FULL.items() <= body.items()
    saved = db.get(Tag, body["id"])
    assert (saved.name, saved.color) == tuple(FULL.values())


def test_color_has_a_default(ana):
    assert create(ana, "/tags", name="exam")["color"] == "#3B82F6"


def test_tags_are_listed_by_name(ana):
    assert ana.get("/api/tags").json() == []
    tags = [create(ana, "/tags", name=name) for name in ("reading", "exam", "homework")]

    response = ana.get("/api/tags")

    assert response.status_code == 200
    assert response.json() == sorted(tags, key=lambda tag: tag["name"])


def test_get_tag(ana):
    tag = create(ana, "/tags", **FULL)

    response = ana.get(f"/api/tags/{tag['id']}")

    assert response.status_code == 200
    assert response.json() == tag


@pytest.mark.parametrize("changes", [{"name": "final exam"}, {"color": "#10b981"}, {"name": "exam"}, {}])
def test_edit_changes_only_the_fields_sent(ana, changes):
    tag = create(ana, "/tags", **FULL)

    response = ana.patch(f"/api/tags/{tag['id']}", json=changes)

    assert response.status_code == 200
    assert response.json() == tag | changes
    assert ana.get(f"/api/tags/{tag['id']}").json() == tag | changes


def test_name_is_trimmed_and_can_have_100_characters(ana):
    assert create(ana, "/tags", name=f" {'n' * 100}\n")["name"] == "n" * 100


INVALID = [
    {"name": None},
    {"name": " "},
    {"name": "n" * 101},
    {"name": "ex\0am"},
    {"color": None},
    {"color": ""},
    {"color": "#FFF"},
    {"color": "3B82F6"},
    {"color": "#3B82F6FF"},
    {"color": "#GGGGGG"},
    {"color": "#3B82F6\n"},
    {"color": "blue"},
    {"colour": "#3B82F6"},
    {"user_id": 1},
]


@pytest.mark.parametrize("fields", INVALID)
def test_invalid_values_are_refused(ana, fields):
    tag = create(ana, "/tags", **FULL)

    created = ana.post("/api/tags", json={"name": "other"} | fields)
    edited = ana.patch(f"/api/tags/{tag['id']}", json=fields)

    assert (created.status_code, edited.status_code) == (422, 422)
    assert ana.get("/api/tags").json() == [tag]


def test_name_is_required(ana):
    assert ana.post("/api/tags", json={"color": "#EF4444"}).status_code == 422


def test_duplicate_name_is_refused(ana):
    exam = create(ana, "/tags", **FULL)
    reading = create(ana, "/tags", name="reading")

    created = ana.post("/api/tags", json={"name": "exam"})
    renamed = ana.patch(f"/api/tags/{reading['id']}", json=FULL)

    assert (created.status_code, renamed.status_code) == (409, 409)
    assert created.json() == renamed.json() == {"detail": "You already have a tag with this name"}
    assert ana.get("/api/tags").json() == [exam, reading]


def test_two_users_can_use_the_same_name(ana, ben):
    create(ana, "/tags", name="exam")
    create(ben, "/tags", name="exam")


def test_deleting_a_tag_keeps_its_tasks(ana, db):
    tag = db.get(Tag, create(ana, "/tags", **FULL)["id"])
    subject = Subject(user_id=tag.user_id, name="Biology")
    task = Task(user_id=tag.user_id, subject=subject, title="Read chapter 1", tags=[tag])
    db.add(task)
    db.commit()

    response = ana.delete(f"/api/tags/{tag.id}")

    assert response.status_code == 204
    assert response.content == b""
    assert db.scalar(select(func.count()).select_from(Tag)) == 0
    db.refresh(task)
    assert task.tags == []


@pytest.mark.parametrize(("tag_id", "status"), [("abc", 422), ("0", 422), (str(2**31), 422), (str(2**31 - 1), 404)])
@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_invalid_and_missing_ids(ana, method, tag_id, status):
    response = ana.request(method, f"/api/tags/{tag_id}", json={} if method == "PATCH" else None)

    assert response.status_code == status
    if status == 404:
        assert response.json() == {"detail": "Tag not found"}
