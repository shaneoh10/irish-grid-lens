from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field

DUBLIN = ZoneInfo("Europe/Dublin")
_TIME_FORMAT = "%d-%b-%Y %H:%M:%S"

FUEL_COLUMNS = {
    "FUEL_COAL": "coal",
    "FUEL_GAS": "gas",
    "FUEL_OTHER_FOSSIL": "other_fossil",
    "FUEL_RENEW": "renewables",
    "FUEL_NET_IMPORT": "net_import",
}


class EirgridRow(BaseModel):
    effective_time: str = Field(alias="EffectiveTime")
    field_name: str = Field(alias="FieldName")
    region: str = Field(alias="Region")
    value: Decimal | None = Field(alias="Value")


class EirgridResponse(BaseModel):
    error_message: str | None = Field(default=None, alias="ErrorMessage")
    last_updated: str | None = Field(default=None, alias="LastUpdated")
    status: str | None = Field(default=None, alias="Status")
    rows: list[EirgridRow] = Field(alias="Rows")


def parse_time(raw: str) -> datetime:
    """EirGrid timestamps are Irish local time with no offset. Convert to UTC."""
    return datetime.strptime(raw, _TIME_FORMAT).replace(tzinfo=DUBLIN).astimezone(UTC)


def _validated(payload: dict[str, Any]) -> tuple[EirgridResponse, datetime | None]:
    response = EirgridResponse.model_validate(payload)

    if response.error_message:
        raise ValueError(f"EirGrid returned an error: {response.error_message}")

    for row in response.rows:
        if row.region != "ALL":
            raise ValueError(f"Unexpected region {row.region!r}")

    updated = parse_time(response.last_updated) if response.last_updated else None
    return response, updated


def to_series_records(
    payload: dict[str, Any], *, field_name: str, column: str
) -> list[dict[str, Any]]:
    """For single-value datasets (demand, wind, solar, CO2)."""
    response, updated = _validated(payload)
    found = {r.field_name for r in response.rows}

    if found and field_name not in found:
        raise ValueError(f"Expected field {field_name!r}, got {sorted(found)}")

    return [
        {
            "effective_at": parse_time(r.effective_time),
            column: r.value,
            "source_updated_at": updated,
        }
        for r in response.rows
        if r.field_name == field_name and r.value is not None
    ]


def to_fuel_mix_records(payload: dict[str, Any]) -> list[dict[str, Any]]:
    response, updated = _validated(payload)
    snapshots: dict[datetime, dict[str, Any]] = {}

    for r in response.rows:
        column = FUEL_COLUMNS.get(r.field_name)
        if column is None:
            raise ValueError(f"Unknown fuel field {r.field_name!r}")
        if r.value is None:
            continue
        at = parse_time(r.effective_time)
        snapshot = snapshots.setdefault(at, {"effective_at": at, "source_updated_at": updated})
        snapshot[column] = r.value

    # Only keep complete snapshots (all five fuels present)
    return [s for s in snapshots.values() if all(c in s for c in FUEL_COLUMNS.values())]
