import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.incident_api.database import Base, get_db
from src.incident_api.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_incident(client):
    response = client.post(
        "/incidents",
        json={"title": "Database unavailable"},
    )

    assert response.status_code == 201
    incident = response.json()
    assert incident["id"] == 1
    assert incident["title"] == "Database unavailable"
    assert incident["status"] == "OPEN"
    assert incident["created_at"] == incident["updated_at"]


def test_retrieve_all_incidents(client):
    client.post("/incidents", json={"title": "First incident"})
    client.post("/incidents", json={"title": "Second incident"})

    response = client.get("/incidents")

    assert response.status_code == 200
    assert [incident["id"] for incident in response.json()] == [1, 2]


def test_retrieve_existing_incident(client):
    client.post("/incidents", json={"title": "Database unavailable"})

    response = client.get("/incidents/1")

    assert response.status_code == 200
    assert response.json()["title"] == "Database unavailable"


def test_retrieve_nonexistent_incident(client):
    response = client.get("/incidents/999")

    assert response.status_code == 404


def test_partially_update_incident(client):
    client.post(
        "/incidents",
        json={
            "title": "Database unavailable",
            "description": "Connection failures.",
            "priority": "HIGH",
            "component": "database",
        },
    )

    response = client.patch("/incidents/1", json={"component": "storage"})

    assert response.status_code == 200
    incident = response.json()
    assert incident["title"] == "Database unavailable"
    assert incident["description"] == "Connection failures."
    assert incident["priority"] == "HIGH"
    assert incident["component"] == "storage"
    assert incident["status"] == "OPEN"


def test_update_nonexistent_incident(client):
    response = client.patch("/incidents/999", json={"title": "Updated"})

    assert response.status_code == 404


def test_delete_incident(client):
    client.post("/incidents", json={"title": "Database unavailable"})

    response = client.delete("/incidents/1")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/incidents/1").status_code == 404


def test_delete_nonexistent_incident(client):
    response = client.delete("/incidents/999")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},
        {"title": "Incident", "priority": "URGENT"},
    ],
)
def test_create_rejects_invalid_request_data(client, payload):
    response = client.post("/incidents", json=payload)

    assert response.status_code == 422
