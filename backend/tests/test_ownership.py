"""Every endpoint needs a login, and no user can reach another user's records."""

import pytest
from helpers import create

from app.main import app

PUBLIC = {("GET", "/api/health"), ("POST", "/api/auth/register"), ("POST", "/api/auth/login")}
# These only ever use the user who is logged in, and have their own tests.
OWN_ACCOUNT = {("POST", "/api/auth/logout"), ("GET", "/api/auth/me")}

LISTS = ["/api/subjects", "/api/tags", "/api/tasks"]
SESSION = {"studied_on": "2026-12-01", "minutes": 30}

# Method, path and a valid body for every endpoint that takes an ID.
BY_ID = [
    ("GET", "/api/subjects/{subject_id}", None),
    ("PATCH", "/api/subjects/{subject_id}", {"name": "Stolen"}),
    ("DELETE", "/api/subjects/{subject_id}", None),
    ("GET", "/api/tags/{tag_id}", None),
    ("PATCH", "/api/tags/{tag_id}", {"name": "stolen"}),
    ("DELETE", "/api/tags/{tag_id}", None),
    ("GET", "/api/tasks/{task_id}", None),
    ("PATCH", "/api/tasks/{task_id}", {"title": "Stolen"}),
    ("DELETE", "/api/tasks/{task_id}", None),
    ("GET", "/api/tasks/{task_id}/sessions", None),
    ("POST", "/api/tasks/{task_id}/sessions", SESSION),
    ("DELETE", "/api/sessions/{session_id}", None),
]
TESTED = (
    {("GET", path) for path in LISTS} | {("POST", path) for path in LISTS} | {(method, path) for method, path, _ in BY_ID}
)


@pytest.fixture
def ids(ana):
    """One record of every type, all belonging to Ana."""
    subject = create(ana, "/subjects", name="Biology")
    # Without tasks, so that only the ownership check can stop it from being deleted.
    empty_subject = create(ana, "/subjects", name="Empty")
    tag = create(ana, "/tags", name="exam")
    task = create(ana, "/tasks", title="Read", subject_id=subject["id"], tag_ids=[tag["id"]])
    session = create(ana, f"/tasks/{task['id']}/sessions", **SESSION)
    return {
        "subject_id": empty_subject["id"],
        "tag_id": tag["id"],
        "task_id": task["id"],
        "session_id": session["id"],
    }


def everything(client, ids):
    paths = [*LISTS, f"/api/tasks/{ids['task_id']}/sessions"]
    return [client.get(path).json() for path in paths]


def test_every_endpoint_is_covered_here():
    """If this fails, add the new endpoint to the lists above."""
    endpoints = {
        (method.upper(), path) for path, methods in app.openapi()["paths"].items() for method in methods
    }

    assert endpoints == TESTED | PUBLIC | OWN_ACCOUNT


@pytest.mark.parametrize(("method", "path"), sorted(TESTED | OWN_ACCOUNT))
def test_login_is_required(client, method, path):
    for name in ("subject_id", "tag_id", "task_id", "session_id"):
        path = path.replace(f"{{{name}}}", "1")

    response = client.request(method, path)

    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}


@pytest.mark.parametrize(("method", "path", "body"), BY_ID)
def test_another_users_record_looks_missing(ana, ben, ids, method, path, body):
    before = everything(ana, ids)

    theirs = ben.request(method, path.format(**ids), json=body)
    missing = ben.request(method, path.format(**dict.fromkeys(ids, 2**31 - 1)), json=body)

    assert (theirs.status_code, missing.status_code) == (404, 404)
    assert theirs.json() == missing.json()
    assert everything(ana, ids) == before


@pytest.mark.parametrize(("method", "path", "body"), BY_ID)
def test_the_owner_can_reach_the_same_record(ana, ids, method, path, body):
    assert ana.request(method, path.format(**ids), json=body).status_code in (200, 201, 204)


def test_lists_contain_only_own_records(ana, ben, ids):
    assert [ben.get(path).json() for path in LISTS] == [[], [], []]

    subject = create(ben, "/subjects", name="Biology")
    tag = create(ben, "/tags", name="exam")
    task = create(ben, "/tasks", title="Read", subject_id=subject["id"], tag_ids=[tag["id"]])

    assert [ben.get(path).json() for path in LISTS] == [[subject], [tag], [task]]
    assert ben.get("/api/tasks", params={"status": "pending"}).json() == [task]


@pytest.mark.parametrize("theirs", ["subject_id", "tag_id"])
def test_task_cannot_use_another_users_subject_or_tag(ana, ben, ids, theirs):
    subject = create(ben, "/subjects", name="Biology")
    tag = create(ben, "/tags", name="exam")
    task = create(ben, "/tasks", title="Read", subject_id=subject["id"], tag_ids=[tag["id"]])
    fields = {"subject_id": ids["subject_id"]} if theirs == "subject_id" else {"tag_ids": [tag["id"], ids["tag_id"]]}

    created = ben.post("/api/tasks", json={"title": "Read", "subject_id": subject["id"]} | fields)
    edited = ben.patch(f"/api/tasks/{task['id']}", json=fields)

    assert (created.status_code, edited.status_code) == (404, 404)
    assert ben.get("/api/tasks").json() == [task]


def test_no_response_contains_user_id(ana, ids):
    assert "user_id" not in str(everything(ana, ids))
    assert "user_id" not in str(app.openapi()["components"]["schemas"])
