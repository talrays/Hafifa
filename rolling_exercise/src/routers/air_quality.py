from datetime import date

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.schemas import AirQualityResponse, BestCityResponse, UploadResponse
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
    "/air-quality",
    response_model=AirQualityResponse,
    summary="Get city air quality snapshot",
)
async def get_air_quality(
    city: str,
    date: date | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> AirQualityResponse:
    return await air_quality_service.get_snapshot(session, city, date)


@router.get(
    "/air-quality/best-cities",
    response_model=list[BestCityResponse],
    summary="Get best cities",
)
async def get_best_cities(
    session: AsyncSession = Depends(get_session),
) -> list[BestCityResponse]:
    return await air_quality_service.get_best_cities(session)


@router.get(
    "/air-quality/cities/{city}/history",
    response_model=list[AirQualityResponse],
    summary="Get city AQI history",
)
async def get_city_history(
    city: str,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[AirQualityResponse]:
    return await air_quality_service.get_history(
        session, city, start_date, end_date
    )
