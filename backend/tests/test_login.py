import pytest

from app.models import User
from app.security import TokenData, hash_password, read_token
from app.seed import DEMO_PASSWORD, seed

EMAIL = "ana.login@example.com"
PASSWORD = "Str0ng!pass"


@pytest.fixture
def user(db):
    user = User(email=EMAIL, password_hash=hash_password(PASSWORD))
    db.add(user)
    db.commit()
    return user


def login(client, email=EMAIL, password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


@pytest.mark.parametrize("email", [EMAIL, "Ana.Login@Example.COM"])
def test_login(client, user, email):
    response = login(client, email=email)

    assert response.status_code == 200
    body = response.json()
    assert body.keys() == {"access_token", "token_type"}
    assert body["token_type"] == "bearer"
    assert read_token(body["access_token"]) == TokenData(user.id, user.token_version)


@pytest.mark.parametrize("email", ["ana@example.com", "ben@example.com"])
def test_demo_users_can_log_in_but_their_password_is_too_weak_to_register(client, db, email):
    seed(db)

    assert login(client, email=email, password=DEMO_PASSWORD).status_code == 200
    register = client.post("/api/auth/register", json={"email": "x@example.com", "password": DEMO_PASSWORD})
    assert register.status_code == 422


def test_wrong_password_and_unknown_email_look_the_same(client, user):
    wrong_password = login(client, password="Wr0ng!pass")
    unknown_email = login(client, email="nobody@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json() == {"detail": "Wrong email or password"}
    assert wrong_password.headers["www-authenticate"] == unknown_email.headers["www-authenticate"]


def test_unknown_email_still_checks_a_hash(client, monkeypatch):
    checked = []
    monkeypatch.setattr("app.routers.auth.verify_password", lambda *args: checked.append(args) or True)

    assert login(client, email="nobody@example.com").status_code == 401
    assert len(checked) == 1


def test_empty_password_is_refused(client, user):
    assert login(client, password="").status_code == 422
