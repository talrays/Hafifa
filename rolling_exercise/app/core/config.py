import logging
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core import constant

logger = logging.getLogger(__name__)

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class LoggingSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    log_file: Path
    log_level: LogLevel

    @field_validator("log_level", mode="before")
    @classmethod
    def normalize_log_level(cls, log_level: str) -> str:
        return log_level.upper()

    @field_validator("log_file", mode="before")
    @classmethod
    def resolve_log_file_path(cls, log_file: str | Path) -> Path:
        path = Path(log_file)

        if not path.is_absolute():
            return constant.ROOT_DIR / path

        return path


class Settings(BaseModel):
    logging: LoggingSettings


def _load_settings() -> Settings:
    env_path = constant.ROOT_DIR / ".env"
    kwargs: dict = {}

    if env_path.is_file():
        kwargs["_env_file"] = env_path

    try:
        return Settings(logging=LoggingSettings(**kwargs))
    except ValidationError as exc:
        logger.error(f"Missing or invalid configuration:\n{exc}")
        raise


settings = _load_settings()
