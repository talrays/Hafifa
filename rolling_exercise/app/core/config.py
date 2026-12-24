import logging
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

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