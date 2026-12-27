import logging
from pathlib import Path

from app.core.config import LoggingSettings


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

    handler = logging.FileHandler(log_path, encoding=logging_settings.log_file_encoding)
    handler.setFormatter(
        logging.Formatter(
            fmt=logging_settings.log_record_format,
            style="{",
            datefmt=logging_settings.log_record_date_format,
        )
    )
    root.addHandler(handler)
