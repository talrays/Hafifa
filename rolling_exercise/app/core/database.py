from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import DatabaseSettings, settings
from app.models import Base


def _create_engine(database_settings: DatabaseSettings) -> AsyncEngine:
    return create_async_engine(
        database_settings.database_url,
        pool_size=database_settings.pool_size,
        max_overflow=database_settings.max_overflow,
        pool_timeout=database_settings.pool_timeout,
        pool_recycle=database_settings.pool_recycle,
        pool_pre_ping=database_settings.pool_pre_ping,
    )


engine = _create_engine(settings.database)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session