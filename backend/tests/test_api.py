from collections.abc import Iterator
from typing import get_args

import pytest
from fastapi.testclient import TestClient

from app.api import SERIES, SeriesName
from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c


def test_series_names_match_registry() -> None:
    assert set(get_args(SeriesName)) == set(SERIES)


def test_unknown_series_is_rejected(client: TestClient) -> None:
    assert client.get("/api/series/nonsense").status_code == 422


def test_from_must_be_before_to(client: TestClient) -> None:
    response = client.get(
        "/api/series/wind", params={"from": "2026-12-08T10:00:00Z", "to": "2026-12-08T09:00:00Z"}
    )
    assert response.status_code == 422


def test_range_is_capped(client: TestClient) -> None:
    response = client.get(
        "/api/series/wind", params={"from": "2026-01-01T00:00:00Z", "to": "2026-06-01T00:00:00Z"}
    )
    assert response.status_code == 422
