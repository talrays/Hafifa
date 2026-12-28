from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import AlertResponse


async def list_alerts(
    session: AsyncSession,
    measurement_date: date | None,
    city: str | None,
) -> list[AlertResponse]:
    """Return alerts, optionally filtered by date and city."""
    raise NotImplementedError
