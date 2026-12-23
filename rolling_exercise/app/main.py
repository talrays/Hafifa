from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    setup_logging(settings)
    yield


app = FastAPI(
    title="Air Quality API",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["meta"])
def health() -> Dict[str, str]:
    return {"status": "ok"}
