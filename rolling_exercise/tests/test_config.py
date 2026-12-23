import logging
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core import constant
from app.core.config import get_settings


def test_get_settings_requires_log_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(constant, "ROOT_DIR", tmp_path)
    monkeypatch.delenv("LOG_FILE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    with pytest.raises(ValidationError):
        get_settings()


def test_get_settings_logs_configuration_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(constant, "ROOT_DIR", tmp_path)
    monkeypatch.delenv("LOG_FILE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    with caplog.at_level(logging.ERROR):
        with pytest.raises(ValidationError):
            get_settings()

    assert "Missing or invalid configuration" in caplog.text
