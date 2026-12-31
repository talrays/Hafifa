"""Pydantic schemas for the HTTP API."""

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
    aqi: float
    aqi_level: AqiLevel


class AqiHistoryResponse(BaseModel):
    date: date
    aqi: float
    aqi_level: AqiLevel


class CityAverageResponse(BaseModel):
    city: str
    aqi: float


class BestCityResponse(BaseModel):
    city: str
    aqi: float


class AlertResponse(BaseModel):
    id: int
    measurement_id: int
    date: date
    city: str
    aqi: float
