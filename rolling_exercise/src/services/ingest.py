from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession

from calculate_aqi import calculate_aqi
from src.dto import MeasurementDTO
from src.schemas import AqiLevel, UploadResponse


def _parse_air_quality_csv(content: bytes) -> tuple[list[MeasurementDTO], int]:
    raise NotImplementedError


def _score_pollutants(pm25: float, no2: float, co2: float) -> tuple[float, AqiLevel]:
    aqi, aqi_level = calculate_aqi(pm25, no2, co2)
    return float(aqi), cast(AqiLevel, aqi_level)


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    rows, skipped = _parse_air_quality_csv(content)
    raise NotImplementedError