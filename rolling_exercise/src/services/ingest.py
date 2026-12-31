from sqlalchemy.ext.asyncio import AsyncSession

from src.dto import MeasurementDTO
from src.schemas import UploadResponse


def _parse_air_quality_csv(content: bytes) -> tuple[list[MeasurementDTO], int]:
    raise NotImplementedError


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    rows, skipped = _parse_air_quality_csv(content)
    raise NotImplementedError
