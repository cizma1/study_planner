import pytest
from sqlalchemy import func, select

from app.models import User
from app.security import verify_password

EMAIL = "new@example.com"
PASSWORD = "Str0ng!pass"


def register(client, email=EMAIL, password=PASSWORD):
    return client.post("/api/auth/register", json={"email": email, "password": password})


def failed_rules(response):
    """The codes of the password rules the response says were broken."""
    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["type"] == "password_rules"
    assert error["loc"] == ["body", "password"]
    assert all(rule["message"] for rule in error["ctx"]["failed"])
    return [rule["code"] for rule in error["ctx"]["failed"]]


def test_register(client, db):
    response = register(client)

    assert response.status_code == 201
    user = db.scalar(select(User).where(User.email == EMAIL))
    body = response.json()
    assert body.keys() == {"id", "email", "created_at"}
    assert (body["id"], body["email"]) == (user.id, EMAIL)
    assert user.password_hash != PASSWORD
    assert verify_password(PASSWORD, user.password_hash)


def test_email_is_stored_in_lowercase(client):
    assert register(client, email="New.User@Example.COM").json()["email"] == "new.user@example.com"


@pytest.mark.parametrize("email", [EMAIL, "NEW@Example.com"])
def test_taken_email_is_refused(client, db, email):
    register(client)
    response = register(client, email=email)

    assert response.status_code == 409
    assert response.json() == {"detail": "This email is already registered"}
    assert db.scalar(select(func.count()).select_from(User)) == 1


@pytest.mark.parametrize("email", ["", "not-an-email", "a@b"])
def test_invalid_email_is_refused(client, email):
    response = register(client, email=email)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "email"]


# Password rules: each case breaks only the rules listed.


def test_password_too_short(client):
    assert failed_rules(register(client, password="Aa1!567")) == ["length"]


def test_password_too_long(client):
    assert failed_rules(register(client, password="Aa1!" + "x" * 125)) == ["length"]


def test_password_without_uppercase(client):
    assert failed_rules(register(client, password="str0ng!pass")) == ["uppercase"]


def test_password_without_lowercase(client):
    assert failed_rules(register(client, password="STR0NG!PASS")) == ["lowercase"]


def test_password_without_number(client):
    assert failed_rules(register(client, password="Strong!pass")) == ["number"]


def test_password_without_special_character(client):
    assert failed_rules(register(client, password="Str0ngpass")) == ["special"]


def test_space_is_not_a_special_character(client):
    assert failed_rules(register(client, password="Str0ng pass")) == ["special"]


def test_accented_letter_is_not_a_special_character(client):
    assert failed_rules(register(client, password="Str0ngčšpass")) == ["special"]


def test_all_broken_rules_are_reported(client):
    assert failed_rules(register(client, password="abc")) == ["length", "uppercase", "number", "special"]
    assert failed_rules(register(client, password="")) == ["length", "uppercase", "lowercase", "number", "special"]


@pytest.mark.parametrize("length", [8, 128])
def test_password_length_limits_are_accepted(client, length):
    password = "Aa1!" + "x" * (length - 4)
    assert len(password) == length

    assert register(client, password=password).status_code == 201


def test_password_is_not_trimmed(client):
    register(client, password=f" {PASSWORD} ")
    login = {"email": EMAIL, "password": PASSWORD}

    assert client.post("/api/auth/login", json=login).status_code == 401
    assert client.post("/api/auth/login", json=login | {"password": f" {PASSWORD} "}).status_code == 200


@pytest.mark.parametrize(
    "body",
    [
        {"email": EMAIL, "password": "weak-secret"},
        {"email": "not-an-email", "password": "weak-secret"},
        {"password": "weak-secret"},
        {"email": EMAIL, "password": ["weak-secret"]},
    ],
    ids=["weak", "bad-email", "missing-email", "wrong-type"],
)
@pytest.mark.parametrize("path", ["register", "login"])
def test_validation_errors_never_repeat_the_password(client, path, body):
    response = client.post(f"/api/auth/{path}", json=body)

    if path == "register":
        assert response.status_code == 422
    assert "weak-secret" not in response.text
