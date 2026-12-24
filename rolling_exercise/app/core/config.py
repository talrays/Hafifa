import logging
from pathlib import Path

from pydantic import ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core import constant

logger = logging.getLogger(__name__)


def _normalize_log_level(value: str) -> str:
    level = value.upper()

    if level not in constant.LOG_LEVELS:
        raise ValueError(
            f"log_level must be one of: {', '.join(sorted(constant.LOG_LEVELS))}"
        )

    return level


def _resolve_path_under_root(value: str | Path) -> Path:
    path = Path(value)

    if not path.is_absolute():
        path = constant.ROOT_DIR / path

    return path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    log_file: Path
    log_level: str

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return _normalize_log_level(value)

    @field_validator("log_file", mode="before")
    @classmethod
    def resolve_log_file_path(cls, value: str | Path) -> Path:
        return _resolve_path_under_root(value)


def _load_settings() -> Settings:
    env_path = constant.ROOT_DIR / ".env"
    kwargs: dict = {}

    if env_path.is_file():
        kwargs["_env_file"] = env_path

    try:
        return Settings(**kwargs)
    except ValidationError as exc:
        logger.error(f"Missing or invalid configuration:\n{exc}")
        raise


settings = _load_settings()
