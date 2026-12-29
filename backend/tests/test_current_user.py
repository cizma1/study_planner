from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config import settings

PROTECTED = [("GET", "/api/auth/me"), ("POST", "/api/auth/logout")]


def make_token(user, key=None, lifetime=timedelta(hours=1)):
    payload = {"sub": str(user.id), "ver": user.token_version, "exp": datetime.now(UTC) + lifetime}
    return jwt.encode(payload, key or settings.secret_key.get_secret_value(), algorithm="HS256")


def assert_refused(client, method, path, headers):
    response = client.request(method, path, headers=headers)

    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_returns_only_public_fields(client, add_user):
    user, headers = add_user("ana.me@example.com")
    response = client.get("/api/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json().keys() == {"id", "email", "created_at"}
    assert response.json()["email"] == user.email


@pytest.mark.parametrize(("method", "path"), PROTECTED)
@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Bearer"}, {"Authorization": "Bearer nonsense"}, {"Authorization": "Basic YTpi"}],
    ids=["missing", "empty", "malformed", "other-scheme"],
)
def test_missing_or_malformed_token_is_refused(client, method, path, headers):
    assert_refused(client, method, path, headers)


@pytest.mark.parametrize(("method", "path"), PROTECTED)
def test_expired_token_is_refused(client, add_user, method, path):
    user, _ = add_user("ana.me@example.com")
    token = make_token(user, lifetime=timedelta(seconds=-1))

    assert_refused(client, method, path, {"Authorization": f"Bearer {token}"})


@pytest.mark.parametrize(("method", "path"), PROTECTED)
def test_token_signed_with_another_key_is_refused(client, add_user, method, path):
    user, _ = add_user("ana.me@example.com")
    token = make_token(user, key="another-key-that-is-long-enough-for-hs256")

    assert_refused(client, method, path, {"Authorization": f"Bearer {token}"})


@pytest.mark.parametrize(("method", "path"), PROTECTED)
def test_token_of_a_deleted_user_is_refused(client, db, add_user, method, path):
    user, headers = add_user("ana.me@example.com")
    db.delete(user)
    db.commit()

    assert_refused(client, method, path, headers)
