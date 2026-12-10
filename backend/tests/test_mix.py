from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.mix import snapshot_from_values

T = datetime(2026, 12, 8, 11, 45, tzinfo=UTC)


def values(**overrides: str) -> dict[str, Decimal]:
    base = {"coal": "0", "gas": "50", "other_fossil": "10", "renewables": "40", "net_import": "0"}
    return {k: Decimal(v) for k, v in {**base, **overrides}.items()}


def test_percentages_sum_to_100() -> None:
    snapshot = snapshot_from_values(T, values())
    assert sum(s.percent for s in snapshot.shares) == pytest.approx(100)
    assert snapshot.renewable_percent == pytest.approx(40)


def test_negative_net_import_gets_zero_percent() -> None:
    snapshot = snapshot_from_values(T, values(net_import="-20"))
    imports = next(s for s in snapshot.shares if s.fuel == "net_import")
    assert imports.value == -20
    assert imports.percent == 0
    assert sum(s.percent for s in snapshot.shares) == pytest.approx(100)


def test_all_zero_does_not_divide_by_zero() -> None:
    snapshot = snapshot_from_values(T, values(gas="0", other_fossil="0", renewables="0"))
    assert snapshot.renewable_percent == 0
