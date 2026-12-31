from datetime import date

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.schemas import (
    AirQualityResponse,
    AqiHistoryResponse,
    BestCityResponse,
    CityAverageResponse,
    UploadResponse,
)
from src.services import air_quality as air_quality_service
from src.services.ingest import ingest_csv

router = APIRouter(tags=["air-quality"])


@router.post("/upload", response_model=UploadResponse, summary="Upload air quality data")
async def upload_air_quality_data(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
) -> UploadResponse:
    content = await file.read()
    return await ingest_csv(session, content)


@router.get(
    "/air-quality/best-cities",
    response_model=list[BestCityResponse],
    summary="Get best cities",
)
async def get_best_cities(
    limit: int = Query(default=3, ge=1),
    session: AsyncSession = Depends(get_session),
) -> list[BestCityResponse]:
    return await air_quality_service.get_best_cities(session, limit)


@router.get(
    "/air-quality/cities/{city}/history",
    response_model=list[AqiHistoryResponse],
    summary="Get city AQI history",
)
async def get_city_history(
    city: str,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[AqiHistoryResponse]:
    return await air_quality_service.get_history(
        session, city, start_date, end_date
    )


@router.get(
    "/air-quality/cities/{city}/average",
    response_model=CityAverageResponse,
    summary="Get city AQI average",
)
async def get_city_average(
    city: str,
    session: AsyncSession = Depends(get_session),
) -> CityAverageResponse:
    return await air_quality_service.get_city_average(session, city)


@router.get(
    "/air-quality",
    response_model=list[AirQualityResponse],
    summary="Get air quality data",
)
async def list_air_quality(
    city: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[AirQualityResponse]:
    return await air_quality_service.list_air_quality(
        session, city, start_date, end_date
    )
