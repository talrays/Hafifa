import logging
from pathlib import Path

from app.core.config import LoggingSettings
from app.core.logging import setup_logging


def test_setup_logging_writes_to_configured_file(tmp_path: Path) -> None:
    log_file = tmp_path / "app.log"
    setup_logging(LoggingSettings(log_file=log_file, log_level="INFO"))

    logging.getLogger("app").info("app started")

    assert "app started" in log_file.read_text(encoding="utf-8")
