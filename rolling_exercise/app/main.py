from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import init_db
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging(settings.logging)
    init_db()
    yield


app = FastAPI(
    title="Air Quality API",
    version="0.1.0",
    lifespan=lifespan,
)
