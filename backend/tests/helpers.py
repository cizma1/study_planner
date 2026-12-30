from fastapi.testclient import TestClient


def create(client: TestClient, path: str, **fields) -> dict:
    """Create a record through the API and return it."""
    response = client.post(f"/api{path}", json=fields)
    assert response.status_code == 201, response.text
    return response.json()
