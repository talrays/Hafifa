import logging
from datetime import date
from typing import cast

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import CityNotFound
from src.models import Measurement
from src.schemas import (
    AirQualityResponse,
    AqiHistoryResponse,
    AqiLevel,
    BestCityResponse,
    CityAverageResponse,
)

logger = logging.getLogger(__name__)

BEST_CITIES_LIMIT = 3

_AQI_LEVEL_THRESHOLDS = (
    (50, "Good"),
    (100, "Moderate"),
    (150, "Unhealthy for Sensitive Groups"),
    (200, "Unhealthy"),
    (300, "Very Unhealthy"),
    (500, "Hazardous"),
)


def _aqi_level_from_score(aqi: float) -> AqiLevel:
    for threshold, level in _AQI_LEVEL_THRESHOLDS:
        if aqi <= threshold:
            return cast(AqiLevel, level)
    return "Hazardous"


def _daily_aqi_averages():
    return (
        select(
            Measurement.city,
            Measurement.date,
            func.avg(Measurement.aqi).label("aqi"),
        ).group_by(Measurement.city, Measurement.date)
    )


def _normalize_city(city: str) -> str:
    return city.strip()


async def _require_city(session: AsyncSession, city: str) -> str:
    city = _normalize_city(city)
    known = await session.scalar(
        select(Measurement.id).where(Measurement.city == city).limit(1)
    )
    if known is None:
        raise CityNotFound(city)
    return city


async def list_air_quality(
    session: AsyncSession,
    city: str | None,
    start_date: date | None,
    end_date: date | None,
) -> list[AirQualityResponse]:
    if city is not None:
        city = await _require_city(session, city)

    stmt = _daily_aqi_averages()
    if city is not None:
        stmt = stmt.where(Measurement.city == city)
    if start_date is not None:
        stmt = stmt.where(Measurement.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Measurement.date <= end_date)
    stmt = stmt.order_by(Measurement.date, Measurement.city)

    rows = (await session.execute(stmt)).all()
    results = [
        AirQualityResponse(
            city=row.city,
            date=row.date,
            aqi=float(row.aqi),
            aqi_level=_aqi_level_from_score(float(row.aqi)),
        )
        for row in rows
    ]
    logger.info(
        "Listed air quality city=%s start=%s end=%s days=%s",
        city,
        start_date,
        end_date,
        len(results),
    )
    return results


async def get_history(
    session: AsyncSession,
    city: str,
    start_date: date | None,
    end_date: date | None,
) -> list[AqiHistoryResponse]:
    city = await _require_city(session, city)

    stmt = _daily_aqi_averages().where(Measurement.city == city)
    if start_date is not None:
        stmt = stmt.where(Measurement.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Measurement.date <= end_date)
    stmt = stmt.order_by(Measurement.date)

    rows = (await session.execute(stmt)).all()
    history = [
        AqiHistoryResponse(
            date=row.date,
            aqi=float(row.aqi),
            aqi_level=_aqi_level_from_score(float(row.aqi)),
        )
        for row in rows
    ]
    logger.info(
        "Air quality history city=%s start=%s end=%s days=%s",
        city,
        start_date,
        end_date,
        len(history),
    )
    return history


async def get_city_average(
    session: AsyncSession, city: str
) -> CityAverageResponse:
    city = await _require_city(session, city)
    average = await session.scalar(
        select(func.avg(Measurement.aqi)).where(Measurement.city == city)
    )
    if average is None:
        raise CityNotFound(city)

    result = CityAverageResponse(city=city, aqi=float(average))
    logger.info("Air quality average city=%s aqi=%s", result.city, result.aqi)
    return result


async def get_best_cities(session: AsyncSession) -> list[BestCityResponse]:
    latest = await session.scalar(select(func.max(Measurement.date)))
    if latest is None:
        return []

    rows = (
        await session.execute(
            _daily_aqi_averages()
            .where(Measurement.date == latest)
            .order_by(func.avg(Measurement.aqi).asc(), Measurement.city.asc())
            .limit(BEST_CITIES_LIMIT)
        )
    ).all()
    cities = [
        BestCityResponse(city=row.city, aqi=float(row.aqi)) for row in rows
    ]
    logger.info("Best cities date=%s count=%s", latest, len(cities))
    return cities
