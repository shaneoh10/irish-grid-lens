import json
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest

from app.ingest.datasets import DATASETS
from app.ingest.eirgrid import parse_time

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((FIXTURES / f"{name}.json").read_text()))


@pytest.mark.parametrize("area", sorted(DATASETS))
def test_fixture_parses(area: str) -> None:
    records = DATASETS[area].parse(load(area))
    assert records, f"no records parsed for {area}"
    assert all(r["effective_at"].tzinfo is not None for r in records)


def test_winter_time_is_utc() -> None:
    assert parse_time("06-Dec-2026 00:15:00").isoformat() == "2026-12-06T00:15:00+00:00"


def test_summer_time_converts_to_utc() -> None:
    assert parse_time("15-Jul-2026 18:00:00").isoformat() == "2026-07-15T17:00:00+00:00"


def test_fuel_mix_is_one_wide_row() -> None:
    records = DATASETS["fuelmix"].parse(load("fuelmix"))
    assert len(records) == 1
    assert records[0]["gas"] == Decimal("74136.54")


def test_error_message_raises() -> None:
    payload = {"ErrorMessage": "bad date", "Rows": []}
    with pytest.raises(ValueError, match="bad date"):
        DATASETS["demandactual"].parse(payload)


def test_wrong_field_name_raises() -> None:
    payload = load("demandactual")
    with pytest.raises(ValueError, match="Expected field"):
        DATASETS["windactual"].parse(payload)
