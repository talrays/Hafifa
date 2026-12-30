import logging
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ValidationError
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


class LoggingSettings(BaseModel):
    log_file: Path
    log_level: LogLevel
    log_record_format: str = "{asctime} {levelname} [{name}] {message}"
    log_record_date_format: str = "%Y-%m-%dT%H:%M:%S"
    log_file_encoding: str = "utf-8"


class DatabaseSettings(BaseModel):
    database_url: str


class AlertSettings(BaseModel):
    aqi_threshold: float


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        extra="ignore",
    )

    logging: LoggingSettings
    database: DatabaseSettings
    alerts: AlertSettings


try:
    settings = Settings()
except ValidationError as exc:
    logger.error(f"Missing or invalid configuration:\n{exc}")
    raise