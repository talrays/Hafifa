"""Data transfer objects for the service layer."""

from datetime import date

from pydantic import BaseModel


class MeasurementDTO(BaseModel):
    date: date
    city: str
    pm25: float
    no2: float
    co2: float
    aqi: float
    aqi_level: str
