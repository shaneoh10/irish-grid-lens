from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimeSeries:
    """Columns shared by every EirGrid table. The timestamp is the primary key."""

    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    source_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class SystemDemand(TimeSeries, Base):
    __tablename__ = "system_demand"
    demand_mw: Mapped[Decimal] = mapped_column(Numeric(10, 2))


class DemandForecast(TimeSeries, Base):
    __tablename__ = "demand_forecast"
    demand_mw: Mapped[Decimal] = mapped_column(Numeric(10, 2))


class WindActual(TimeSeries, Base):
    __tablename__ = "wind_actual"
    wind_mw: Mapped[Decimal] = mapped_column(Numeric(10, 2))


class SolarActual(TimeSeries, Base):
    __tablename__ = "solar_actual"
    solar_mw: Mapped[Decimal] = mapped_column(Numeric(10, 2))


class Co2Emissions(TimeSeries, Base):
    __tablename__ = "co2_emissions"
    tonnes_per_hour: Mapped[Decimal] = mapped_column(Numeric(12, 2))


class FuelMix(TimeSeries, Base):
    __tablename__ = "fuel_mix"
    coal: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    gas: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    other_fossil: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    renewables: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    net_import: Mapped[Decimal] = mapped_column(Numeric(14, 2))  # can be negative
