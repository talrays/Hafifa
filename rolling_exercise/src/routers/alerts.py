from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.schemas import AlertResponse
from src.services import alerts as alerts_service

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[AlertResponse], summary="List alerts")
async def list_alerts(
    date: date | None = Query(default=None),
    city: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[AlertResponse]:
    return await alerts_service.list_alerts(session, date, city)
