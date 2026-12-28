import logging
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


def normalize_log_level(value: object) -> object:
    if isinstance(value, str):
        return value.strip().upper()

    return value


LogLevel = Annotated[
    Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
    BeforeValidator(normalize_log_level),
]


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


class LoggingSettings(AppSettings):
    log_file: Path
    log_level: LogLevel
    log_record_format: str = "{asctime} {levelname} [{name}] {message}"
    log_record_date_format: str = "%Y-%m-%dT%H:%M:%S"
    log_file_encoding: str = "utf-8"


class DatabaseSettings(AppSettings):
    database_url: str


class Settings(AppSettings):
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)


try:
    settings = Settings()
except ValidationError as exc:
    logger.error(f"Missing or invalid configuration:\n{exc}")
    raise
