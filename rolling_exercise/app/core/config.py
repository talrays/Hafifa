import logging
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

from app.core import constant

logger = logging.getLogger(__name__)

def normalize_log_level(value: object) -> object:
    if isinstance(value, str):
        return value.strip().upper()

    return value


LogLevel = Annotated[
    Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
    BeforeValidator(normalize_log_level),
]

_SYNC_TO_ASYNC_DRIVERS = {
    "sqlite": "sqlite+aiosqlite",
    "sqlite+pysqlite": "sqlite+aiosqlite",
    "postgresql": "postgresql+asyncpg",
    "postgres": "postgresql+asyncpg",
    "postgresql+psycopg": "postgresql+asyncpg",
    "postgresql+psycopg2": "postgresql+asyncpg",
}


class LoggingSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    log_file: Path
    log_level: LogLevel

    @field_validator("log_file", mode="before")
    @classmethod
    def resolve_log_file_path(cls, log_file: str | Path) -> Path:
        path = Path(log_file)

        if not path.is_absolute():
            return constant.ROOT_DIR / path

        return path


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: str

    @field_validator("database_url")
    @classmethod
    def resolve_database_url(cls, database_url: str) -> str:
        url = make_url(database_url)
        driver = _SYNC_TO_ASYNC_DRIVERS.get(url.drivername, url.drivername)
        url = url.set(drivername=driver)

        if url.get_backend_name() == "sqlite":
            database = url.database

            if (
                database
                and database != ":memory:"
                and not Path(database).is_absolute()
            ):
                url = url.set(database=str(constant.ROOT_DIR / database))

        return url.render_as_string(hide_password=False)


class Settings(BaseModel):
    logging: LoggingSettings
    database: DatabaseSettings


def _env_file_kwargs() -> dict:
    env_path = constant.ROOT_DIR / ".env"

    kwargs: dict = {}

    if env_path.is_file():
        kwargs["_env_file"] = env_path

    return kwargs


def _load_settings() -> Settings:
    kwargs = _env_file_kwargs()

    try:
        return Settings(
            logging=LoggingSettings(**kwargs),
            database=DatabaseSettings(**kwargs),
        )
    except ValidationError as exc:
        logger.error(f"Missing or invalid configuration:\n{exc}")
        raise


settings = _load_settings()
