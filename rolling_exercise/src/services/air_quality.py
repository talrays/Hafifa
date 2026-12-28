from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import AirQualityResponse, BestCityResponse


async def get_snapshot(
    session: AsyncSession, city: str, measurement_date: date | None
) -> AirQualityResponse:
    """Return the city's aggregated AQI for a date, or the latest stored date."""
    raise NotImplementedError


async def get_history(
    session: AsyncSession,
    city: str,
    start_date: date | None,
    end_date: date | None,
) -> list[AirQualityResponse]:
    """Return daily aggregated AQI history for a city."""
    raise NotImplementedError


async def get_best_cities(session: AsyncSession) -> list[BestCityResponse]:
    """Return the three cities with the lowest AQI."""
    raise NotImplementedError
