import logging
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert, Measurement
from src.schemas import AlertResponse

logger = logging.getLogger(__name__)


async def list_alerts(
    session: AsyncSession,
    measurement_date: date | None,
    city: str | None,
) -> list[AlertResponse]:
    stmt = (
        select(
            Alert.id,
            Alert.measurement_id,
            Measurement.date,
            Measurement.city,
            Measurement.aqi,
        ).join(Measurement, Alert.measurement_id == Measurement.id)
    )
    if measurement_date is not None:
        stmt = stmt.where(Measurement.date == measurement_date)
    if city is not None:
        stmt = stmt.where(Measurement.city == city.strip())
    stmt = stmt.order_by(Measurement.date, Alert.id)

    rows = (await session.execute(stmt)).all()
    alerts = [
        AlertResponse(
            id=row.id,
            measurement_id=row.measurement_id,
            date=row.date,
            city=row.city,
            aqi=float(row.aqi),
        )
        for row in rows
    ]
    logger.info(
        "Listed alerts date=%s city=%s count=%s",
        measurement_date,
        city,
        len(alerts),
    )
    return alerts