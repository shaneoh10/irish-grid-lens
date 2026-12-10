from datetime import datetime
from decimal import Decimal

from app.ingest.eirgrid import FUEL_COLUMNS
from app.models import FuelMix
from app.schemas import MixShare, MixSnapshot


def snapshot_from_values(time: datetime, values: dict[str, Decimal]) -> MixSnapshot:
    """Percentages are shares of the positive components only.

    A negative net_import means Ireland is exporting, so it gets 0% rather than
    breaking the pie chart. The raw value is still returned.
    """
    total = sum((max(v, Decimal(0)) for v in values.values()), Decimal(0))
    shares = [
        MixShare(
            fuel=fuel,
            value=float(v),
            percent=float(max(v, Decimal(0)) / total * 100) if total else 0.0,
        )
        for fuel, v in values.items()
    ]
    renewable = next((s.percent for s in shares if s.fuel == "renewables"), 0.0)
    return MixSnapshot(time=time, shares=shares, renewable_percent=renewable)


def snapshot_from_row(row: FuelMix) -> MixSnapshot:
    values = {column: getattr(row, column) for column in FUEL_COLUMNS.values()}
    return snapshot_from_values(row.effective_at, values)
