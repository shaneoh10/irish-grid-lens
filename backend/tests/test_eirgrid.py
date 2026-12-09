import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest

from app.ingest.datasets import DATASETS
from app.ingest.eirgrid import parse_time

FIXTURES = Path(__file__).parent / "fixtures"


def load(area: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((FIXTURES / f"{area}.json").read_text()))


@pytest.mark.parametrize("area", sorted(DATASETS))
def test_real_payload_parses(area: str) -> None:
    records = DATASETS[area].parse(load(area))

    assert records
    assert all(r["effective_at"].tzinfo is not None for r in records)
    times = [r["effective_at"] for r in records]
    assert len(times) == len(set(times))  # no duplicate timestamps


@pytest.mark.parametrize("area", sorted(DATASETS))
def test_upstream_error_raises(area: str) -> None:
    with pytest.raises(ValueError, match="bad date"):
        DATASETS[area].parse({"ErrorMessage": "bad date", "Rows": []})


@pytest.mark.parametrize("area", sorted(DATASETS))
def test_wrong_region_raises(area: str) -> None:
    payload = load(area)
    payload["Rows"][0]["Region"] = "NI"
    with pytest.raises(ValueError, match="region"):
        DATASETS[area].parse(payload)


def test_fuel_mix_is_one_complete_row() -> None:
    records = DATASETS["fuelmix"].parse(load("fuelmix"))

    assert len(records) == 1
    for column in ("coal", "gas", "other_fossil", "renewables", "net_import"):
        assert isinstance(records[0][column], Decimal)


def test_fuel_mix_unknown_fuel_raises() -> None:
    payload = load("fuelmix")
    payload["Rows"][0]["FieldName"] = "FUEL_NUCLEAR"
    with pytest.raises(ValueError, match="Unknown fuel"):
        DATASETS["fuelmix"].parse(payload)


def test_only_forecast_overwrites() -> None:
    assert {a for a, d in DATASETS.items() if d.overwrite} == {"demandforecast"}


def test_winter_time_is_utc() -> None:
    assert parse_time("06-Dec-2026 00:15:00") == datetime(2026, 12, 6, 0, 15, tzinfo=UTC)


def test_summer_time_is_one_hour_behind_utc() -> None:
    assert parse_time("15-Jul-2026 18:00:00") == datetime(2026, 7, 15, 17, 0, tzinfo=UTC)
