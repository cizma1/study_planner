import pytest

EMAIL = "ana.logout@example.com"


@pytest.fixture
def log_in(client):
    def log_in():
        response = client.post("/api/auth/login", json={"email": EMAIL, "password": "Str0ng!pass"})
        assert response.status_code == 200
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return log_in


def me(client, headers):
    return client.get("/api/auth/me", headers=headers).status_code


def test_logout_ends_every_session_of_only_that_user(client, add_user, log_in):
    add_user(EMAIL)
    _, other_user = add_user("ben.logout@example.com")
    laptop, phone = log_in(), log_in()
    assert [me(client, headers) for headers in (laptop, phone, other_user)] == [200, 200, 200]

    response = client.post("/api/auth/logout", headers=laptop)

    assert response.status_code == 204
    assert response.content == b""
    assert [me(client, headers) for headers in (laptop, phone, other_user)] == [401, 401, 200]
    assert client.post("/api/auth/logout", headers=laptop).status_code == 401


def test_user_can_log_in_again_after_logout(client, add_user, log_in):
    add_user(EMAIL)
    client.post("/api/auth/logout", headers=log_in())

    assert me(client, log_in()) == 200
