from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Measurement
from src.schemas import UploadResponse

ALERT_AQI_THRESHOLD = 300
REQUIRED_COLUMNS = ("date", "city", "PM2.5", "NO2", "CO2")


def _parse_air_quality_csv(content: bytes) -> tuple[list[Measurement], int]:
    raise NotImplementedError


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    raise NotImplementedError
