from dataclasses import dataclass
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import AqiLevel, UploadResponse

ALERT_AQI_THRESHOLD = 300
REQUIRED_COLUMNS = ("date", "city", "PM2.5", "NO2", "CO2")


@dataclass(frozen=True)
class MeasurementRow:
    date: date
    city: str
    pm25: float
    no2: float
    co2: float
    aqi: float
    aqi_level: AqiLevel


def _parse_air_quality_csv(content: bytes) -> tuple[list[MeasurementRow], int]:
    """Validate CSV rows, skip corrupt data, and score AQI."""
    raise NotImplementedError


async def _save_measurements(
    session: AsyncSession, rows: list[MeasurementRow]
) -> int:
    """Persist valid rows and create alerts when AQI is over ALERT_AQI_THRESHOLD."""
    raise NotImplementedError


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    """Parse a CSV upload, persist valid rows, and return save counts."""
    rows, skipped = _parse_air_quality_csv(content)
    alerts = await _save_measurements(session, rows)
    return UploadResponse(saved=len(rows), skipped=skipped, alerts=alerts)