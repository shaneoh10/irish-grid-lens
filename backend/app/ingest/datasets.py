from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from functools import partial
from typing import Any
from urllib.parse import quote

from app.ingest.eirgrid import to_fuel_mix_records, to_series_records
from app.models import (
    Base,
    Co2Emissions,
    DemandForecast,
    FuelMix,
    SolarActual,
    SystemDemand,
    WindActual,
)

BASE_URL = "https://www.eirgrid.ie/api/graph-data"


@dataclass(frozen=True)
class Dataset:
    area: str  # the `area` query param, also used in S3 keys
    model: type[Base]
    parse: Callable[[dict[str, Any]], list[dict[str, Any]]]
    overwrite: bool = False  # True where upstream revises values (forecasts)

    def url(self, day: date) -> str:
        # Built manually: %b is locale-dependent, so keep this English-only
        return f"{BASE_URL}?area={self.area}&region=ALL&date={quote(day.strftime('%d %b %Y'))}"


# Verify the area and field_name values against the real dashboard calls
DATASETS: dict[str, Dataset] = {
    d.area: d
    for d in [
        Dataset(
            "demandactual",
            SystemDemand,
            partial(to_series_records, field_name="SYSTEM_DEMAND", column="demand_mw"),
        ),
        Dataset(
            "demandforecast",
            DemandForecast,
            partial(to_series_records, field_name="DEMAND_FORECAST_VALUE", column="demand_mw"),
            overwrite=True,
        ),
        Dataset("fuelmix", FuelMix, to_fuel_mix_records),
        Dataset(
            "windactual",
            WindActual,
            partial(to_series_records, field_name="WIND_ACTUAL", column="wind_mw"),
        ),
        Dataset(
            "solaractual",
            SolarActual,
            partial(to_series_records, field_name="SOLAR_ACTUAL", column="solar_mw"),
        ),
        Dataset(
            "co2emissions",
            Co2Emissions,
            partial(to_series_records, field_name="CO2_EMISSIONS", column="tonnes_per_hour"),
        ),
    ]
}
