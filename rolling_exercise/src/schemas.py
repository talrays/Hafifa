from datetime import date
from typing import Literal

from pydantic import BaseModel

AqiLevel = Literal[
    "Good",
    "Moderate",
    "Unhealthy for Sensitive Groups",
    "Unhealthy",
    "Very Unhealthy",
    "Hazardous",
]


class UploadResponse(BaseModel):
    saved: int
    skipped: int
    alerts: int


class AirQualityResponse(BaseModel):
    city: str
    date: date
    pm25: float
    no2: float
    co2: float
    aqi: float
    aqi_level: AqiLevel


class BestCityResponse(BaseModel):
    city: str
    aqi: float


class AlertResponse(BaseModel):
    id: int
    measurement_id: int
    date: date
    city: str
    aqi: float
