import csv
import io
import logging
from datetime import datetime
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession

from calculate_aqi import calculate_aqi
from src.core.exceptions import CsvFormatError
from src.models import Alert, Measurement
from src.schemas import AqiLevel, UploadResponse

logger = logging.getLogger(__name__)

ALERT_AQI_THRESHOLD = 300
REQUIRED_COLUMNS = ("date", "city", "PM2.5", "NO2", "CO2")


def _parse_air_quality_csv(content: bytes) -> tuple[list[Measurement], int]:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CsvFormatError("Uploaded file is not a usable air-quality CSV.") from exc

    reader = csv.DictReader(io.StringIO(text))
    headers = reader.fieldnames
    if not headers or any(column not in headers for column in REQUIRED_COLUMNS):
        raise CsvFormatError("Uploaded file is not a usable air-quality CSV.")

    rows: list[Measurement] = []
    skipped = 0
    for line_number, raw in enumerate(reader, start=2):
        parsed = _row_from_csv(raw, line_number)
        if parsed is None:
            skipped += 1
            continue
        rows.append(parsed)

    return rows, skipped


def _row_from_csv(raw: dict[str, str | None], line_number: int) -> Measurement | None:
    try:
        measurement_date = datetime.strptime((raw.get("date") or "").strip(), "%Y-%m-%d").date()
        city = (raw.get("city") or "").strip()
        pm25 = float((raw.get("PM2.5") or "").strip())
        no2 = float((raw.get("NO2") or "").strip())
        co2 = float((raw.get("CO2") or "").strip())
        if not city:
            raise ValueError("city is empty")
        aqi, aqi_level = _score_pollutants(pm25, no2, co2)
    except (TypeError, ValueError):
        logger.warning("Skipping corrupt CSV row %s: %s", line_number, raw)
        return None

    return Measurement(
        date=measurement_date,
        city=city,
        pm25=pm25,
        no2=no2,
        co2=co2,
        aqi=aqi,
        aqi_level=aqi_level,
    )


def _score_pollutants(pm25: float, no2: float, co2: float) -> tuple[float, AqiLevel]:
    aqi, aqi_level = calculate_aqi(pm25, no2, co2)
    return float(aqi), cast(AqiLevel, aqi_level)


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    """Parse a CSV upload, persist valid rows, and return save counts."""
    rows, skipped = _parse_air_quality_csv(content)
    alerts = 0
    for measurement in rows:
        if measurement.aqi > ALERT_AQI_THRESHOLD:
            measurement.alert = Alert()
            alerts += 1
        session.add(measurement)
    await session.commit()
    logger.info(
        "Ingested CSV: saved=%s skipped=%s alerts=%s",
        len(rows),
        skipped,
        alerts,
    )
    return UploadResponse(saved=len(rows), skipped=skipped, alerts=alerts)
