from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.db import get_session
from app.main import app


class FakeSession:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    async def execute(self, *_: Any, **__: Any) -> None:
        if self.fail:
            raise ConnectionError("db down")


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_db_ok(client: TestClient) -> None:
    app.dependency_overrides[get_session] = lambda: FakeSession()
    assert client.get("/health/db").status_code == 200


def test_health_db_down(client: TestClient) -> None:
    app.dependency_overrides[get_session] = lambda: FakeSession(fail=True)
    assert client.get("/health/db").status_code == 503
