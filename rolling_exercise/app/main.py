from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.alerts import models as _alert_models  # noqa: F401
from app.core.config import settings
from app.core.database import init_db
from app.core.logging import setup_logging
from app.measurements import models as _measurement_models  # noqa: F401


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