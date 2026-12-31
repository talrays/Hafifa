import logging

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from starlette.requests import Request

from src.core.error_handlers import (
    STATUS_MAP,
    app_error,
    not_implemented,
    register_error_handlers,
)
from src.core.exceptions import AppError, CsvFormatError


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


def test_status_map_covers_app_errors() -> None:
    assert set(STATUS_MAP) == set(AppError.__subclasses__())


async def test_app_error_logs_warning_for_csv_format(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.WARNING):
        response = await app_error(_request(), CsvFormatError())

    assert response.status_code == 400
    assert response.body == b'{"detail":"Failed to parse CSV file."}'
    assert "Handled CsvFormatError status=400 path=/upload" in caplog.text


async def test_not_implemented_logs_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.ERROR):
        response = await not_implemented(_request("/alerts"), NotImplementedError())

    assert response.status_code == 501
    assert response.body == b'{"detail":"Not implemented"}'
    assert "Handled NotImplementedError status=501 path=/alerts" in caplog.text


async def test_registered_handler_maps_csv_format_error() -> None:
    app = FastAPI()
    register_error_handlers(app)

    @app.post("/upload")
    def upload() -> None:
        raise CsvFormatError("bad encoding")

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post("/upload")

    assert response.status_code == 400
    assert response.json()["detail"] == "Failed to parse CSV file. bad encoding"
