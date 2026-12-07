import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cloud Study Timer" in response.data


def test_create_and_fetch_session(client):
    res = client.post("/api/sessions", json={"topic": "AWS Security", "duration_seconds": 600})
    assert res.status_code == 201
    data = res.get_json()
    assert data["topic"] == "AWS Security"

    list_res = client.get("/api/sessions")
    assert list_res.status_code == 200
    assert len(list_res.get_json()) >= 1


def test_reject_invalid_session(client):
    res = client.post("/api/sessions", json={"topic": "", "duration_seconds": -5})
    assert res.status_code == 400
