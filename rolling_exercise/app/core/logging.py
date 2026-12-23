import logging
from pathlib import Path

from app.core import constant
from app.core.config import Settings


def setup_logging(settings: Settings) -> None:
    log_path = settings.log_file.resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(getattr(logging, settings.log_level))

    for handler in root.handlers:
        if (
            isinstance(handler, logging.FileHandler)
            and Path(handler.baseFilename) == log_path
        ):
            return

    handler = logging.FileHandler(log_path, encoding=constant.LOG_FILE_ENCODING)
    handler.setFormatter(
        logging.Formatter(
            fmt=constant.LOG_RECORD_FORMAT,
            style="{",
            datefmt=constant.LOG_RECORD_DATE_FORMAT,
        )
    )
    root.addHandler(handler)
