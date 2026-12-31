import os
from collections.abc import AsyncGenerator
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]

os.environ.setdefault("LOGGING__LOG_FILE", str(_ROOT / "logs" / "test_api.log"))
os.environ.setdefault("LOGGING__LOG_LEVEL", "INFO")
os.environ.setdefault(
    "DATABASE__DATABASE_URL",
    "postgresql+asyncpg://air_quality:air_quality@localhost:5432/air_quality",
)
os.environ.setdefault("ALERTS__AQI_THRESHOLD", "300")

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.core.config import settings
from src.core.database import get_session
from src.main import app
from src.models import Base

CSV_HEADER = "date,city,PM2.5,NO2,CO2"


def air_quality_csv(*rows: str, header: str = CSV_HEADER) -> bytes:
    return ("\n".join((header, *rows)) + "\n").encode()


@pytest.fixture
async def db_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(settings.database.database_url, poolclass=NullPool)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        await connection.execute(
            text("TRUNCATE TABLE alerts, measurements RESTART IDENTITY CASCADE")
        )
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.fixture
async def client(db_engine: AsyncEngine) -> AsyncGenerator[AsyncClient, None]:
    session_factory = async_sessionmaker(db_engine, expire_on_commit=False)

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client
    app.dependency_overrides.clear()
