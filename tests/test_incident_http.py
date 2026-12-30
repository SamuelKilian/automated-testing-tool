import os
from collections.abc import Callable, Iterator
from uuid import uuid4

import httpx
import pytest


@pytest.fixture
def api_client() -> Iterator[httpx.Client]:
    base_url = os.getenv("INCIDENT_API_BASE_URL")
    if not base_url:
        pytest.skip("Set INCIDENT_API_BASE_URL to run HTTP integration tests.")

    with httpx.Client(base_url=base_url.rstrip("/"), timeout=10.0) as client:
        yield client


@pytest.fixture
def incident_factory(
    api_client: httpx.Client,
) -> Iterator[Callable[[], httpx.Response]]:
    incident_ids: list[int] = []

    def create_incident() -> httpx.Response:
        title = f"http-integration-{uuid4().hex}"
        response = api_client.post(
            "/incidents",
            json={
                "title": title,
                "description": "Temporary HTTP integration test incident.",
                "priority": "HIGH",
                "component": "http-integration-test",
            },
        )
        assert response.status_code == 201, response.text
        incident_ids.append(response.json()["id"])
        return response

    yield create_incident

    for incident_id in incident_ids:
        response = api_client.delete(f"/incidents/{incident_id}")
        assert response.status_code in {204, 404}, response.text


def test_health_endpoint_returns_healthy(api_client: httpx.Client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_post_incidents_creates_incident(
    incident_factory: Callable[[], httpx.Response],
):
    response = incident_factory()
    incident = response.json()

    assert incident["id"] > 0
    assert incident["title"].startswith("http-integration-")
    assert incident["status"] == "OPEN"


def test_get_incidents_lists_created_incident(
    api_client: httpx.Client,
    incident_factory: Callable[[], httpx.Response],
):
    created_id = incident_factory().json()["id"]

    response = api_client.get("/incidents")

    assert response.status_code == 200
    assert created_id in {incident["id"] for incident in response.json()}


def test_get_incident_returns_created_incident(
    api_client: httpx.Client,
    incident_factory: Callable[[], httpx.Response],
):
    created = incident_factory().json()

    response = api_client.get(f"/incidents/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["title"] == created["title"]


def test_patch_incident_updates_requested_fields(
    api_client: httpx.Client,
    incident_factory: Callable[[], httpx.Response],
):
    created = incident_factory().json()

    response = api_client.patch(
        f"/incidents/{created['id']}",
        json={"component": "http-integration-updated"},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["component"] == "http-integration-updated"
    assert updated["title"] == created["title"]
    assert updated["priority"] == "HIGH"


def test_delete_incident_returns_no_content(
    api_client: httpx.Client,
    incident_factory: Callable[[], httpx.Response],
):
    created_id = incident_factory().json()["id"]

    response = api_client.delete(f"/incidents/{created_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert api_client.get(f"/incidents/{created_id}").status_code == 404


def test_get_nonexistent_incident_returns_not_found(api_client: httpx.Client):
    response = api_client.get("/incidents/0")

    assert response.status_code == 404
