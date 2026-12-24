from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import engine, init_db
from app.core.logging import setup_logging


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
