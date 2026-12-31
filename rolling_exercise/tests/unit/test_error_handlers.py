import json
import logging

import pytest
from starlette.requests import Request

from src.core.error_handlers import app_error, not_implemented
from src.core.exceptions import CsvFormatError


def _request(path: str = "/upload") -> Request:
    return Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": [],
            "client": ("test", 50000),
            "server": ("test", 80),
        }
    )


async def test_app_error_logs_warning_for_csv_format(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.WARNING):
        response = await app_error(_request(), CsvFormatError())

    assert response.status_code == 400
    assert json.loads(response.body) == {"detail": "Failed to parse CSV file."}
    assert any(record.levelno == logging.WARNING for record in caplog.records)


async def test_not_implemented_logs_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.ERROR):
        response = await not_implemented(_request("/alerts"), NotImplementedError())

    assert response.status_code == 501
    assert json.loads(response.body) == {"detail": "Not implemented"}
    assert any(record.levelno == logging.ERROR for record in caplog.records)
