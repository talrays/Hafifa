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

_ENV_FILE = constant.ROOT_DIR / ".env"
_SETTINGS_CONFIG = SettingsConfigDict(
    env_file=_ENV_FILE if _ENV_FILE.is_file() else None,
    extra="ignore",
)


class LoggingSettings(BaseSettings):
    model_config = _SETTINGS_CONFIG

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
    model_config = _SETTINGS_CONFIG

    database_url: str

    @field_validator("database_url")
    @classmethod
    def resolve_database_url(cls, database_url: str) -> str:
        url = make_url(database_url)

        if url.get_backend_name() != "sqlite":
            return database_url

        database = url.database

        if (
            database
            and database != ":memory:"
            and not Path(database).is_absolute()
        ):
            url = url.set(database=str(constant.ROOT_DIR / database))
            return url.render_as_string(hide_password=False)

        return database_url


class Settings(BaseModel):
    logging: LoggingSettings
    database: DatabaseSettings


try:
    settings = Settings(
        logging=LoggingSettings(),
        database=DatabaseSettings(),
    )
except ValidationError as exc:
    logger.error(f"Missing or invalid configuration:\n{exc}")
    raise
