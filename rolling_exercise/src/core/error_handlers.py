from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions import CsvFormatError

_CSV_FORMAT_ERROR_DETAIL = "Uploaded file is not a usable air-quality CSV."


def _csv_format_error_detail(exc: CsvFormatError) -> str:
    extra = str(exc).strip()[:500]
    if extra:
        return f"{_CSV_FORMAT_ERROR_DETAIL} {extra}"
    return _CSV_FORMAT_ERROR_DETAIL


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CsvFormatError)
    async def csv_format_error(
        _request: Request, exc: CsvFormatError
    ) -> JSONResponse:
        detail = _csv_format_error_detail(exc)

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": detail},
        )

    @app.exception_handler(NotImplementedError)
    async def not_implemented(
        _request: Request, _exc: NotImplementedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            content={"detail": "Not implemented"},
        )
