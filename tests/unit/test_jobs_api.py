from collections.abc import Iterator
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_repository
from app.infra.memory_repo import InMemoryJobRepository
from app.main import app

TENANT = UUID("11111111-1111-1111-1111-111111111111")


@pytest.fixture
def client() -> Iterator[TestClient]:
    repo = InMemoryJobRepository()  # a fresh, empty repo for every test
    app.dependency_overrides[get_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


def job_body(**changes: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "tenant_id": str(TENANT),
        "documents": [{"name": "contract.txt", "content": "The parties agree..."}],
        "instructions": "Summarize the obligations.",
    }
    body.update(changes)
    return body


def create(client: TestClient, key: str = "key-1", **changes: Any) -> Any:
    return client.post("/jobs", json=job_body(**changes), headers={"Idempotency-Key": key})


def test_create_returns_202_and_location(client: TestClient) -> None:
    response = create(client)
    assert response.status_code == 202
    job = response.json()
    assert job["status"] == "queued"
    assert response.headers["location"] == f"/jobs/{job['id']}"


def test_get_returns_the_job(client: TestClient) -> None:
    created = create(client).json()
    response = client.get(f"/jobs/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_unknown_id_returns_404(client: TestClient) -> None:
    assert client.get(f"/jobs/{uuid4()}").status_code == 404


def test_missing_idempotency_key_returns_422(client: TestClient) -> None:
    assert client.post("/jobs", json=job_body()).status_code == 422


def test_empty_documents_returns_422(client: TestClient) -> None:
    assert create(client, documents=[]).status_code == 422


def test_same_key_twice_returns_same_job(client: TestClient) -> None:
    first = create(client, key="same").json()
    second = create(client, key="same").json()
    assert first["id"] == second["id"]


def test_same_key_different_tenant_creates_two_jobs(client: TestClient) -> None:
    first = create(client, key="same").json()
    second = create(client, key="same", tenant_id=str(uuid4())).json()
    assert first["id"] != second["id"]