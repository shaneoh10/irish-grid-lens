from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm.attributes import InstrumentedAttribute

from app.db import SessionDep
from app.mix import snapshot_from_row
from app.models import (
    Co2Emissions,
    DemandForecast,
    FuelMix,
    SolarActual,
    SystemDemand,
    WindActual,
)
from app.schemas import MixSnapshot, Point, SeriesResponse

router = APIRouter(prefix="/api")

MAX_RANGE = timedelta(days=31)

SeriesName = Literal["demand", "forecast", "wind", "solar", "co2"]

# name -> (unit, time column, value column)
SERIES: dict[str, tuple[str, InstrumentedAttribute[datetime], InstrumentedAttribute[Decimal]]] = {
    "demand": ("MW", SystemDemand.effective_at, SystemDemand.demand_mw),
    "forecast": ("MW", DemandForecast.effective_at, DemandForecast.demand_mw),
    "wind": ("MW", WindActual.effective_at, WindActual.wind_mw),
    "solar": ("MW", SolarActual.effective_at, SolarActual.solar_mw),
    "co2": ("tCO2/hr", Co2Emissions.effective_at, Co2Emissions.tonnes_per_hour),
}


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


def time_range(
    start: Annotated[datetime | None, Query(alias="from")] = None,
    end: Annotated[datetime | None, Query(alias="to")] = None,
) -> tuple[datetime, datetime]:
    end_at = _aware(end) if end else datetime.now(UTC) + timedelta(hours=24)
    start_at = _aware(start) if start else end_at - timedelta(hours=48)
    if start_at >= end_at:
        raise HTTPException(status_code=422, detail="'from' must be before 'to'")
    if end_at - start_at > MAX_RANGE:
        raise HTTPException(status_code=422, detail="Range cannot exceed 31 days")
    return start_at, end_at


RangeDep = Annotated[tuple[datetime, datetime], Depends(time_range)]


@router.get("/mix/current")
async def current_mix(session: SessionDep) -> MixSnapshot:
    row = await session.scalar(select(FuelMix).order_by(FuelMix.effective_at.desc()).limit(1))
    if row is None:
        raise HTTPException(status_code=404, detail="No fuel mix data yet")
    return snapshot_from_row(row)


@router.get("/mix/history")
async def mix_history(session: SessionDep, window: RangeDep) -> list[MixSnapshot]:
    start, end = window
    result = await session.scalars(
        select(FuelMix)
        .where(FuelMix.effective_at >= start, FuelMix.effective_at <= end)
        .order_by(FuelMix.effective_at)
    )
    return [snapshot_from_row(row) for row in result]


@router.get("/series/{name}")
async def series(name: SeriesName, session: SessionDep, window: RangeDep) -> SeriesResponse:
    unit, time_col, value_col = SERIES[name]
    start, end = window
    result = await session.execute(
        select(time_col, value_col).where(time_col >= start, time_col <= end).order_by(time_col)
    )
    return SeriesResponse(
        name=name,
        unit=unit,
        points=[Point(time=t, value=float(v)) for t, v in result.all()],
    )
