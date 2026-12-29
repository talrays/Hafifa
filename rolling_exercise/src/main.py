from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.config import settings
from src.core.database import engine, init_db
from src.core.error_handlers import register_error_handlers
from src.core.logging import setup_logging
from src.routers.air_quality import router as air_quality_router
from src.routers.alerts import router as alerts_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging(settings.logging)
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(
    title="Air Quality API",
    version="0.1.0",
    lifespan=lifespan,
)
register_error_handlers(app)
app.include_router(air_quality_router)
app.include_router(alerts_router)
