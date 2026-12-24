import logging
from pathlib import Path

from app.core.config import LoggingSettings

LOG_RECORD_FORMAT = "{asctime} {levelname} [{name}] {message}"
LOG_RECORD_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"
LOG_FILE_ENCODING = "utf-8"


def setup_logging(logging_settings: LoggingSettings) -> None:
    log_path = logging_settings.log_file.resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(getattr(logging, logging_settings.log_level))

    for handler in root.handlers:
        if (
            isinstance(handler, logging.FileHandler)
            and Path(handler.baseFilename) == log_path
        ):
            return

    handler = logging.FileHandler(log_path, encoding=LOG_FILE_ENCODING)
    handler.setFormatter(
        logging.Formatter(
            fmt=LOG_RECORD_FORMAT,
            style="{",
            datefmt=LOG_RECORD_DATE_FORMAT,
        )
    )
    root.addHandler(handler)
