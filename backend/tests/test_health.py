from app.config import settings


def test_health_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_database_unavailable(client_without_database):
    response = client_without_database.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unavailable"}


def test_health_error_hides_connection_details(client_without_database, caplog):
    response = client_without_database.get("/api/health")

    assert "secret" not in response.text
    assert "127.0.0.1" not in response.text
    assert "secret_password" not in caplog.text


def test_cors_allows_listed_origin(client):
    origin = settings.cors_origin_list[0]
    response = client.get("/api/health", headers={"Origin": origin})

    assert response.headers["access-control-allow-origin"] == origin


def test_cors_ignores_unlisted_origin(client):
    response = client.get("/api/health", headers={"Origin": "http://not-allowed.example"})

    assert "access-control-allow-origin" not in response.headers
