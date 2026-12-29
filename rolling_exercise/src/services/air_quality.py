from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import (
    AirQualityResponse,
    AqiHistoryResponse,
    BestCityResponse,
    CityAverageResponse,
)


async def list_air_quality(
    session: AsyncSession,
    city: str | None,
    start_date: date | None,
    end_date: date | None,
) -> list[AirQualityResponse]:
    raise NotImplementedError


async def get_history(
    session: AsyncSession,
    city: str,
    start_date: date | None,
    end_date: date | None,
) -> list[AqiHistoryResponse]:
    raise NotImplementedError


async def get_city_average(
    session: AsyncSession, city: str
) -> CityAverageResponse:
    raise NotImplementedError


async def get_best_cities(session: AsyncSession) -> list[BestCityResponse]:
    raise NotImplementedError
