from datetime import datetime

from pydantic import BaseModel


class Point(BaseModel):
    time: datetime
    value: float


class SeriesResponse(BaseModel):
    name: str
    unit: str
    points: list[Point]


class MixShare(BaseModel):
    fuel: str
    value: float
    percent: float


class MixSnapshot(BaseModel):
    time: datetime
    shares: list[MixShare]
    renewable_percent: float
