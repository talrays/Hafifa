from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Measurement
from src.schemas import UploadResponse


def _parse_air_quality_csv(content: bytes) -> tuple[list[Measurement], int]:
    raise NotImplementedError


async def ingest_csv(session: AsyncSession, content: bytes) -> UploadResponse:
    rows, skipped = _parse_air_quality_csv(content)
    raise NotImplementedError
